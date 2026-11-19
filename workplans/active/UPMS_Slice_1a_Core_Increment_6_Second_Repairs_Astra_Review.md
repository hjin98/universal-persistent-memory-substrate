# UPMS Slice 1a-core Increment 6 Second Repairs Review (Astra)

**Reviewer:** OpenAI family; Codex, based on GPT-6. GPT-6 Astra is the model named by the supplied invocation; that deployment identifier is not independently attested here.  
**Harness:** Codex read-only tools. No subagents, tests, mutants or application execution.  
**Date:** 19 November 2026, America/Chicago.  
**Governing method:** Task `protocol_version`: none; applicable SSDP 7.2.1. Software-implementation review workflow applied.  
**Independence:** Outside the stated Anthropic author family. This review is not blind and shares model-family and documentary dependencies with the preceding Astra reviews.

## 1. Files and hashes

All **12 supplied hashes match**, including a completion recheck.

Reviewed HEAD: `4b4f2d7070bc61e76e521b8f7e0202d9a0db8416`. Comparison baseline: `6793aa6058ce68653a35838b7e55ebc528fdf0b5`.

Paths are repository-relative; `active/` below means `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `11706238f0677d2e5b9cdd20537152bc08c36c25c72ebbed7f34ce81e76ab3e2` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `active/UPMS_Review_Request_Slice_1a_Core_Increment_6_Repairs.md` | `701ae5c84a2d6ecd4b9294830deac64bbe14a652a0af18ae5c45dd03855865ba` |
| `active/UPMS_Slice_1a_Core_Increment_6_Repairs_Astra_Review.md` | `7b9319db9c41abb52a4df935e6e466ef5f8dcfddb94f81e0636f8c3bddb002ac` |
| `src/upms/README.md` | `a2ff71807151b166de41419c5068ace0c265f2b02214b93590cc62118b7c3ba0` |
| `src/upms/restore.py` | `a4da86e8977b3e7e237897c1a163a2ab0af28ea7da1c472acc7a4499d6cf7550` |
| `src/upms/logged.py` | `0473b02049a34fb1119b37fe8092606a0479a64ec929d124e9bef951a08a2edf` |
| `src/upms/recovery_log.py` | `1827bfbfd15115e593986f7d929631cfc2f35f4680530f964bbdb61303afe83b` |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` |
| `src/upms/backup.py` | `b21c2bacd01af70edbad3b5a4fb4f0759751f2371c9ecff5d34dc5f48ab6ae67` |
| `tests/test_restore.py` | `b7cf5600cb88b30c69097daa09f1cb20a53c64f4036eb9b70582fe0dbcdb1e01` |
| `tests/README.md` | `2bf70b59de64eaeb2bbc60951faccae9c42ae62106c81cb2e3ef0fa112734042` |

Additional authority, dependency and evidence bindings:

| File | SHA-256 |
| --- | --- |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `history/SEMANTIC_EVOLUTION.md` | `74fcf27326af2fcc060934d9b0475074c0838046b9d7ed40bc24d6cb8badb91b` |
| `workplans/README.md` | `62840866a7f7455c57404931b2da2ae87e7c71359b16f9f8b5af38d7b481c3c9` |
| `active/UPMS_Gate0_Probe_P13_Stage1_2026-11-19.md` | `72392dcc3cedecdc44093351da377ad31d913910b6e9c387c5a0bb836520cdc6` |
| `active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |

## 2. SERIOUS CHALLENGE

### SC-R6A-01 — Sustained, high, D4; library scope exclusion remains adequate

**Locations:** D4 0.48 §§14.4–14.6 and 15; implementation README increment-6 claim, I-52 and F-R6-01.

The archive does not recover the credential-verification server key. Restoring credential hashes therefore does not establish authentication using the original credentials after machine loss.

The declared trusted-caller library boundary remains sufficient for this review: owner identities, confirmation callbacks and the in-place-log assertion are trusted inputs. It does not close authenticated recovery or waive its D4 requirements.

**Disposition:** Open at D4. Specify verifier-key recovery or recovery-kit-authorized credential replacement, including service credentials and invalidation.

No new challenge to the adequacy of accepted D1/D2 authority is established. The findings below concern D4 concretization.

## 3. Findings

These are **source-derived counterexamples**, not executed reproductions.

### F-R6S-01 — High, blocking: child success can return before its missing log decision is repaired

**Locations:** `restore.py:719–723`; `logged.py:239–260,285–318`; `recovery_log.py:404–435`.

**Contract:** D4 §14.2’s decision durability before acknowledgment; §14.4 step 3’s ordinary log-first path for the reissued request.

**Counterexample:**

1. Resolution R commits and dispositions the original entry. Its child N is a permission revision.
2. N’s canonical transaction commits, including its idempotency row and result.
3. Appending `commit(N)` fails before writing the decision—for example, a transient local-log write error. The initial `resolve()` call raises.
4. Restore log availability and retry R with identical arguments, without restarting or separately resolving N.

R’s stored-result path repairs R’s own implications and flushes existing frames. It does not run `_resolve_before()` or manufacture N’s missing decision.

`_deliver_reissue()` then finds N’s canonical row and directly returns a committed `CommitResult`. The log still contains N without its decision. `flush_pending()` cannot repair a decision that was never appended.

This bypasses the existing `_stored()`/`_resolve()` completion behavior. It also recreates a recovery hazard: an older archive plus that surviving log lacks N’s canonical row and decision, so a subsequent restore classifies the already-returned child success as unresolved.

**Bounded repair:** Deliver an existing child through the existing logged completion/retry machinery using N’s original entry and binding. Preserve its arguments, receipt behavior, authorization, containment and decision-durability checks. Do not rebuild N from current state.

A narrower API may return R alone and explicitly report N as requiring separate completion; it must not return committed child success while N’s required decision is absent.

**Discriminating check:** Interrupt N after its canonical commit but before `_decide`, retry R, and require either a durable `commit(N)` before child success or an explicit incomplete-child result. The current tests cover completed N, not this boundary.

### F-R6S-02 — Medium, blocking for the unrestricted exemption: backup cleanup can overwrite uncertainty about the same inventory item

**Locations:** `logged.py:180–184,199–203,414–417`; `backup.py:1113–1146,1220–1231,1433–1444`; `backup.py:673–682`; README I-49.

**Contract:** D4 §14.4 step 3’s containment of unknown outcomes; §14.5’s inventory and attempt reporting. Section 14.6 distinguishes its acknowledgment containment from `restore_unresolved`; “the backup writer keeps running” does not establish that an uncertain inventory item may be treated as an ordinary interrupted publication.

**Counterexample:**

1. Archive A predates publication of copy B.
2. The available later log contains committed `staged` and `verified` transitions for B, then operation E requesting `current` with `attempt="succeeded"`, but no decision for E. A contains no canonical outcome for E.
3. Restore A with that log. Replay reconstructs B as `verified`, leaves E unresolved, and contains its result scope.
4. Run the backup writer before the owner dispositions E.

The writer builds a new archive and then calls `recover()`. That routine sees B’s reconstructed `verified` row as an interrupted publication. It can delete B’s claimed names and submit a **new** transition for B with `attempt="failed"`.

The blanket `archive_copy` exemption admits that transition. `_resolve_before()` correctly skips E, and E remains unresolved, but the same inventory row now records a failed historical publication attempt. Its attempted success remains explicitly unknown. `_write()` retains the newly assigned attempt through subsequent lifecycle changes.

The distinction matters: E may have committed in the lost canonical state. With a surviving **copy** ending before E’s decision, the original publication may even have finished before the loss. That supported unproven-restore trajectory cannot establish that B’s attempt failed.

The exemption therefore does not directly execute or decide E, but it permits another request to mutate the very inventory item whose historical transition remains unresolved. Preserving E’s position guard alone is insufficient.

**Bounded repair:** Narrow support to backup runs that cannot touch unresolved inventory items. The simplest conservative limit is to refuse the writer **before target cleanup or deletion** while an unresolved `archive_copy` exists, until owner disposition. An item-specific exclusion is also possible if cleanup, rotation and transitions consistently honor it.

This is a suitable scope restriction under D-147; reconstructing the lost publication outcome is unnecessary. A guard only at `record()` is too late because `_remove_claimed()` deletes target objects first.

**Discriminating check:** Restore an unresolved `archive_copy` transition for B, then attempt a backup. Assert that B’s target bytes, inventory state and attempt outcome remain unchanged and E receives no decision. The added test uses an unresolved **permission revision**, so it does not exercise this interaction.

### F-R6S-03 — Low, bounded documentation/API discrepancy: pending delivery does not complete N

**Locations:** `restore.py:706–712,724–725`; README I-50.

**Counterexample:** N’s operation entry exists, but an interruption occurred before its canonical transaction. Retry R. `_pending_reference()` returns a Boolean, and `_deliver_reissue()` returns the literal string `"pending"`. It neither retries N nor completes it. Repeating R alone repeats that result.

This is safer than rebuilding N, and it does not falsely report success. It nevertheless contradicts the request and README claim that a pending N “completes by its own identity.”

**Bounded repair:** Prefer an explicit limit if automatic continuation is unnecessary: document that R’s retry reports pending child delivery, identify N and state the supported separate completion path. Otherwise use N’s stored entry through ordinary logged resolution. A restore-unresolved N must continue to require owner disposition.

This discrepancy is not independently the basis for NO-PASS.

## 4. Disposition of earlier findings

“Closed” means the stated counterexample is removed by source inspection. It does not mean independently demonstrated runtime closure.

| Item | Disposition |
| --- | --- |
| **SC-R6A-01** | **Open at D4; library scope exclusion accepted.** Authentication after machine loss remains unestablished. |
| **F-R6A-01** | **Original counterexample remains closed.** Both position guards remain. The new inventory exemption has a separate containment interaction, F-R6S-02. |
| **F-R6A-02** | **Original R/disposition counterexample remains closed.** R’s implications are completed on retry/start-up. N’s bypass of ordinary decision completion is F-R6S-01. |
| **F-R6A-03** | **Original authorization and request-identity counterexamples remain closed.** Same-argument reissue retries and receipt-only R now avoid the previous failures. |
| **F-R6A-04** | **Prior bounded closure retained.** No changes to the closed grant schema or processor restrictions in this repair. |
| **F-R6A-05** | **Prior undeployed-schema closure retained.** No new migration-compatibility claim. |
| **F-R6A-06** | **Closed for the reviewed damage cases.** Complete-frame authentication failure, archive trailing bytes, manifest mismatch and the oversized length header are refused. |
| **F-R6A-07** | **Prior closure retained.** The authorization/visibility repair is unchanged. |
| **F-R6A-08** | **Closed for the reviewed unsupported-commit cases.** Both a commit decision and a committed canonical row without a handler refuse restore. |
| **F-R6R-01** | **Closed.** `_torn()` rejects a complete header exceeding `MAX_ENTRY_BYTES`; incomplete headers and incomplete frames with admissible lengths remain supported. |
| **F-R6R-02** | **Original counterexample closed.** Completed N is no longer rebuilt after immediate retry or intervening permission changes. Delivery still has F-R6S-01 and F-R6S-03. |
| **F-R6R-03** | **Closed.** N’s identity comes from R’s logged replayable state; a receipt-only R need not contain `reissue_request`. |
| **F-R6R-04** | **Closed.** Replay consults the canonical row before classifying the outcome as unknown and refuses an unsupported known commit. The module description is reconciled. |

## 5. Checks and evidence limits

I inspected the repair diff against `6793aa6`, the changed tests and surrounding restore suite, and the relevant log-first, committer, framing, replay, prefix-closure and backup inventory paths.

The repairs do establish useful improvements:

- Invalid oversized framing no longer silently becomes the shorter proven prefix.
- Successful reissues retain their original child identity and result.
- Restored resolution receipts no longer require lost result fields.
- Unsupported committed rows are no longer misclassified merely because a handler is absent.
- The archive prefix waiter itself does not decide unresolved entries.

The new archive test demonstrates, by its source and assertions, the intended permission-unresolved scenario and an `undecided` closure record. It uses a **0.5-second** configured deadline; it does not measure the production ten-minute wait or restore that newly produced archive within that test.

The author’s **298 tests, OK**, 29 restore tests, and killed mutants remain **author-reported results**. I did not inspect raw execution records or rerun them. The new tests omit the child canonical-commit/decision gap and unresolved inventory-item cleanup.

I make no blanket no-regression claim for increments 1–5. F-R6S-02 specifically concerns interaction with increment 5. Unchanged code and earlier review dispositions are limited evidence, not a fresh qualification of every earlier increment.

## 6. Decision and P-13

**NO-PASS for increment 6 within its stated scope.**

F-R6S-01 provides an independently sufficient concrete counterexample: retrying R can acknowledge N’s committed result without repairing N’s missing log decision. F-R6S-02 prevents accepting the unrestricted `archive_copy` exemption.

The four previous repair counterexamples are removed, but the submitted increment is **not yet fit to support a library-level full P-13 probe as a reviewed implementation**.

SC-R6A-01 does not itself prevent a future library-level probe with the trusted-caller assumptions explicitly declared. Such a probe must distinguish confirmation callbacks and asserted in-place provenance from authenticated recovery and independently established physical provenance.

The stage-1 P-13 record does not establish the operational restore, surviving-log repeat or full restore time. Its transfer-timeout concern and the language-tagging workload limitation remain relevant to probe interpretation.

This review does not pass Gate 0, ratify authority or authorize deployment.

## 7. Disclosures

**Material findings:** F-R6S-01 and F-R6S-02 are blocking implementation findings; F-R6S-03 is a bounded claim discrepancy. SC-R6A-01 remains open. Materiality rests on durable acknowledgment, preservation of unknown historical outcomes and truthful inventory reporting. No new empirical scientific finding was produced.

**Realized results:** I produced hash, diff and source-search observations and this review record. I ran no tests, mutants, restores or probes. I reviewed narrative reports of the author’s test results and selected P-13/language-tagging findings, not their raw runs. Runtime durability, performance, cloud behavior, complete database equality and production fault recovery were not independently evaluated.

**Variants:** I compared **two implementation source states**, the baseline and submitted repairs, and evaluated several documentary failure trajectories. I created and executed **zero implementation or experimental variants**. There was no held-out-data use or empirical selection. The author’s complete development, mutant and selection history was not reconstructed.

**Fresh recorded-tension search:** Beyond the previous reviews, I searched the current D1/D2 texts and ratifications, workplan index, semantic history, the core-6.25 closure ledger, D-147, and the newly recorded P-13 and language-tagging concerns. Searches included current owner revisions, recorded predecessor names, D1 F-31, recovery/history claims and relevant finding identifiers.

| Record/binding | Entries and attributed asserters inspected |
| --- | --- |
| D1 1.22 F-31; **TE-R09, TE-R20, R-03, R-14, F62-07** | The Astra ledger records historical closure against its older bound core. Current core 6.29 and its owner ratification, recorded by Claude, distinguish proven recovery from acknowledged unproven recovery. Older synchronous-replica closure is not transferred wholesale to archive mode. |
| **F-D122-01** | The owner ratification recorded by Claude carries Astra’s predecessor-label editorial debt to the next D1 revision. |
| D2 1.11 §2; **F625-01** | The Astra ledger and owner D-135 retain the omitted-unit editorial debt; the explicit definition governs. |
| **TE-R11, TE-R17, V4-12, V4-15** | The Astra ledger retains open propagation, terminal-warrant and exchange obligations. This review supplies no closure for them. |
| **SC-P6-01** | The ledger and ratification record an owner-decided design response while retaining operational qualification obligations. |
| **F-P13S1-RUN-01**, language-tagging cost | Claude’s records retain open D4/performance concerns with limited empirical scope. I did not independently verify their timings. |

D2 §0.2 assigns recovery behavior to D3/D4. This review does not qualify retrieval methods or reopen their numerical meaning. No additional unraised D1/D2 tension changing this bounded verdict was established.

No suitable connected issue-search tool was available. A fresh native GitHub issue query failed with `error connecting to api.github.com`; external issues remain unsearched. Original owner conversations and complete historical evidence chains were not accessed. Asserter attribution follows record contents.

Memory supplied review-discipline guidance only; current authority and findings were checked against repository files. No file was created, edited, renamed or deleted. This message is the review record for the invoking process to save.

