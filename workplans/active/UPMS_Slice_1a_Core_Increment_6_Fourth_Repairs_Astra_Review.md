# UPMS Slice 1a-core Increment 6 Fourth Repairs Review (Astra)

**Reviewer:** OpenAI family; Codex, based on GPT-6. The supplied invocation specifies `gpt-6-astra`; that deployment identifier was not independently attested.  
**Harness:** Codex read-only tools. No subagents, tests, mutants or application execution.  
**Date:** 19 November 2026, America/Chicago.  
**Governing method:** Task `protocol_version`: none; SSDP 7.2.1 applies. Software-design and software-implementation review workflows used.  
**Independence:** Outside the stated Anthropic author family. This review is not blind and shares model-family and documentary dependencies with earlier Astra reviews.

## 1. Files and hashes

All **nine supplied hashes match**, including a completion recheck.

**Reviewed HEAD:** `d0f92ba22749fcacc3ff0ba9ed6ea37b8e563515`  
**Comparison baseline:** `de28203493563c32d18f2729b0f38ea9dfe99367`

Paths are repository-relative; `active/` below means `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `11706238f0677d2e5b9cdd20537152bc08c36c25c72ebbed7f34ce81e76ab3e2` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `active/UPMS_Review_Request_Slice_1a_Core_Increment_6_Third_Repairs.md` | `db436c09705658879e67bfcaecdf7f3683dd0e8cb16c58c02ba2cd3ce2ad4ab7` |
| `active/UPMS_Slice_1a_Core_Increment_6_Third_Repairs_Astra_Review.md` | `c581b09fd1afcddda51e2d02c4af2e91525473454739feb7b9405a2d343d1fc4` |
| `src/upms/README.md` | `e18913e111ad170796d4b036e6e436a0657958ae9f78b8bf5c1b44546019f944` |
| `src/upms/restore.py` | `5465eb956ce027feabd753096d7c6a0191d5d6641d5ed363e376a2c2547f3a20` |
| `src/upms/logged.py` | `0473b02049a34fb1119b37fe8092606a0479a64ec929d124e9bef951a08a2edf` |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` |
| `tests/test_restore.py` | `a3d5e85f1b838bd381f59e093d6a5340ee473e4f3f64ee034162409b087cece3` |

Additional authority and evidence bindings checked:

| File | SHA-256 |
| --- | --- |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `active/UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` |
| `active/UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md` | `0f0a31708402535e01ee730b5bc0b99df4c0163c7fac4f1f57f643de7a9a9759` |
| `active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_Gate0_Probe_P13_Stage1_2026-11-19.md` | `72392dcc3cedecdc44093351da377ad31d913910b6e9c387c5a0bb836520cdc6` |
| `active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `history/SEMANTIC_EVOLUTION.md` | `74fcf27326af2fcc060934d9b0475074c0838046b9d7ed40bc24d6cb8badb91b` |

Additional inspected implementation dependencies:

| File | SHA-256 |
| --- | --- |
| `src/upms/backup.py` | `b64bdd162441e1d263505ac25bfac0000bcc5b274a6cb3f26decbc71f352da87` |
| `src/upms/recovery_log.py` | `1827bfbfd15115e593986f7d929631cfc2f35f4680530f964bbdb61303afe83b` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `src/upms/bootstrap.py` | `eae17ba4dc658c8dc481a7c3bc06761959fac02f272abc3f3f52fd9e397c5430` |
| `src/upms/authz.py` | `e6d9ce5e072bbd82b72e2a0de3a6f0c67dd0faa78296102628550ddc39df13be` |

## 2. SERIOUS CHALLENGE

### SC-R6A-01 — Sustained, high, D4; library scope exclusion remains adequate

**Locations:** D4 0.48 §§4.2, 14.4–14.6 and 15; `archive.py:522–524`; `bootstrap.py:30–32,53–60`; `authz.py:56–62`; README I-52.

**Counterexample:** After machine loss, the archive restores credential HMACs but not their verification server key. Possession of the original credentials therefore does not establish authentication on the restored instance.

**Disposition:** Open at D4. Specify verifier-key recovery or recovery-kit-authorized credential replacement, including service credentials and invalidation.

The declared library boundary remains adequate: owner identities, confirmation callbacks and surviving-log-in-place assertions are trusted caller inputs. These assumptions must remain explicit in any P-13 report. They do not establish authenticated recovery.

No new Serious Challenge to D1, D2 or D3 is established.

## 3. Findings

### F-R6U-01 — High, blocking regression: overlapping resolution calls can return a logged child’s result before its decision

**Locations:** `restore.py:699–702,724–741`; particularly the new lookup and direct return at **728–732**. Supporting paths: `logged.py:160–163,224–225,311–317`; `committer.py:269–272,501–506`.

**Contract:** D4 0.48 §14.2 step 4 requires the decision to become durable before acknowledgment. README I-50 promises the same for logged N. This requirement remains applicable within the trusted-caller library boundary.

**Concrete counterexample, derived from source and not executed:**

1. The owner calls `resolve(..., choice="reissue", request_id=R)` through call A. R commits, its implied disposition becomes durable, and `ops.run()` releases the operations lock.
2. A enters `_deliver_reissue()`. Its search at lines 724–726 finds no N entry. Pause A immediately before the new SQL lookup.
3. Call B retries **the same R with the same arguments**, using the same live `ops` and committer. B returns R’s stored result through `ops.run()`, then enters `_deliver_reissue()`.
4. B finds neither N’s entry nor N’s row and constructs N. Its ordinary `ops.run()` appends N’s operation entry and commits N’s canonical transaction, including its idempotency row.
5. Pause B after `commit_bound()` returns at `logged.py:315`, before `_decide()` at line 316. N’s canonical transaction has ended. N has an operation entry and committed result, but **no `commit(N)` decision**.
6. Resume A. The lookup at `restore.py:728–730` now finds N’s committed row.
7. A takes line 732 and returns N as **committed**, with its result identity, without acquiring the operations lock, rechecking the operation entry, or completing N’s decision.

A therefore acknowledges N before its decision is durable. No overlapping database transactions, forged inputs, second committer or altered R arguments are needed. B may subsequently complete; that does not undo A’s premature acknowledgment.

The comment “submitted, and refused before it was logged” is not established by this lookup. The query neither selects `log_position` nor requires it to be NULL. An earlier observation that no entry existed cannot classify a row observed later.

**Related manifestation of the same synchronization gap:** Pause A after both lookups find nothing, but before `_reissue()`. Let B complete N. A then rebuilds N against the advanced permission revision and can receive `idempotency_conflict` under N’s existing reference. This preserves the same-argument R retry problem for overlapping calls. It should be handled with the same bounded child-delivery repair, not another independent state mechanism.

**Bounded repair:** Make child classification and creation respect one serialization boundary:

- Return a row directly only when it is established to be an **unlogged** terminal result.
- Route a logged child through entry-based completion before returning its result.
- Prevent the absent-child branch from constructing N after another call has submitted it.

Reuse the existing operations/admission machinery. Simply wrapping the current function in `ops._lock` would deadlock when `_reissue()` calls `ops.run()`, because that lock is non-reentrant; the ownership of the lock must be reconciled.

**Acceptable narrower scope under D-147:** Explicitly require the caller to serialize the **entire `restore.resolve()` invocation**, including child delivery, on a shared instance. Apply that requirement in the probe caller and state that overlapping resolution delivery is unsupported. This is a reasonable library limit and avoids expanding the implementation merely for concurrent convenience delivery. The submitted README does not currently declare that limit; trusted identity and confirmation inputs do not imply it.

**Discriminating check:** Use two identical R calls with controlled scheduling at the boundaries above. Once N’s canonical row exists but its decision does not, A must not return N’s terminal result. Also check the absent/absent-to-concurrent-submission boundary without rebuilding N’s arguments.

### F-R6T-01 repair assessment

**The original sequential counterexample is removed.**

For an already-stored unlogged N, the new lookup uses N’s tenant, principal and request reference and returns the stored outcome, result and result identity. It does not reread the current permission revision or rebuild N.

The test at `tests/test_restore.py:586–605` creates the relevant void row through the real unlogged-refusal path, checks `log_position=NULL`, advances the permission revision, and retries R unchanged. The intervening revision makes removal of the lookup discriminating.

The test injects the `prepare()` refusal rather than realizing the original competing permission transaction. That is adequate to exercise this downstream delivery defect, but it does not cover overlapping child delivery. The reported killed mutant was not independently run or inspected as a raw execution result.

## 4. Disposition of earlier findings

“Closed” means the stated counterexample is removed by source inspection or its applicable prior closure is retained. It does not mean independently rerun runtime qualification.

| Item | Disposition |
| --- | --- |
| **SC-R6A-01** | **Open at D4; library scope exclusion retained.** Authenticated machine-loss recovery remains unestablished. |
| **F-R6A-01** | **Original counterexamples remain closed.** Unresolved-position guards and scope-based admission are unchanged. |
| **F-R6A-02** | **Prior closure retained.** Stored R delivery and startup still complete its implied disposition. |
| **F-R6A-03** | **Original counterexamples remain closed.** R’s owner authorization, changed-argument conflict and repeated-target handling remain. F-R6U-01 concerns overlapping identical calls. |
| **F-R6A-04** | **Prior bounded closure retained.** Grant validation and the built processor restrictions are unchanged. |
| **F-R6A-05** | **Prior undeployed-schema closure retained.** No new migration-compatibility claim. |
| **F-R6A-06** | **Prior damage-case closure retained.** Restore framing and authentication checks are unchanged. |
| **F-R6A-07** | **Prior closure retained.** Visibility-before-containment behavior is unchanged. |
| **F-R6A-08** | **Prior closure retained.** Unsupported known commits still refuse restore instead of becoming unknown outcomes. |
| **F-R6R-01** | **Closed.** Restore’s `_torn()` still rejects an oversized complete length header. |
| **F-R6R-02** | **Sequential logged-child counterexample remains closed.** Overlapping construction can still rebuild N; included in F-R6U-01. |
| **F-R6R-03** | **Closed.** N’s identity still comes from R’s logged state, including receipt-only R. |
| **F-R6R-04** | **Closed.** Replay checks canonical outcome evidence before classifying an entry as unknown. |
| **F-R6S-01** | **Original sequential counterexample remains closed; durability property regresses under overlap.** The new path can bypass entry completion: F-R6U-01. |
| **F-R6S-02** | **Closed within the declared writer limit.** Unresolved `archive_copy` entries still stop `Writer.run()` before lock-file creation or target/copy work. |
| **F-R6S-03** | **Original counterexample remains closed.** An already-observed pending N reaches entry-based completion; a restore-unresolved N is refused by position. |
| **F-R6T-01** | **Closed for its stated sequential counterexample.** N’s unlogged terminal result is preserved without rebuilding. |

## 5. Checks, regression coverage and decision

I checked:

- All supplied hashes, the baseline diff, and the relevant D1/D2/D3/D4 authority bindings.
- R’s authorization, idempotency, implied disposition and receipt-only recovery paths.
- N’s absent, unlogged-terminal, logged-pending and logged-terminal delivery branches.
- The added test and the earlier interrupted-child test, including what their assertions discriminate.
- The unchanged unresolved-position guards, known-outcome replay, restore framing and backup inventory guard.
- Two overlapping-call schedules at the child-existence checks.

The executable change is confined to `_deliver_reissue()`. Under `src/` and `tests/`, the only other changed files are the README and `tests/test_restore.py`. The increment-1–5 implementation files are unchanged relative to `de28203`.

Nevertheless, F-R6U-01 is a concrete regression at increment 6’s interface to the increment-2 decision-durability machinery. Unchanged dependency files do not prevent a caller from bypassing their guarantees.

**NO-PASS for increment 6 within its currently stated scope.**

F-R6T-01’s sequential repair is sound, but F-R6U-01 permits a committed child result to return before its decision. The current scope contains no whole-call serialization precondition excluding that trajectory.

Consequently, I do **not** endorse the submitted increment as ready to support the requested full library-level P-13 probe under only its existing declared assumptions. Either reconcile child delivery or explicitly narrow it to serialized resolution calls and enforce that boundary in the probe.

SC-R6A-01 remains compatible with a library-level probe using declared trusted-caller inputs. Such a probe must still exercise the cloud/kit restore, unproven acknowledgment and containment, surviving-log repeat, restored-state and payload checks, and restore timing. The stage-1 record does not establish those remaining outcomes.

The author’s **301 tests, OK**, including **32 restore tests**, and killed mutant remain author-reported evidence. I did not rerun them or inspect raw execution records. This review is not a fresh qualification of every behavior in increments 1–5, a Gate 0 pass, authority ratification or deployment authorization.

## 6. Disclosures

**Material findings:** One new implementation finding, F-R6U-01, with two manifestations of one child-delivery synchronization gap. F-R6T-01’s original counterexample is closed. SC-R6A-01 remains open. Materiality rests on durable acknowledgment and preservation of terminal request identity. No new empirical scientific finding was produced.

**Realized results:** I produced hash, diff and source-search observations and this review record. I ran no tests, mutants, restores or probes. I reviewed narrative test claims and recorded P-13/language-tagging observations, not their raw runs. Runtime durability, restored-state equality, timing, cloud behavior and process-failure recovery were not independently evaluated. This record provides bounded technical evidence for subsequent gate work.

**Variants:** I compared **two implementation source states**, baseline and submitted repair, and evaluated documentary execution schedules, including the two overlap schedules reported above. I created or executed **zero implementation or experimental variants**. No held-out data or empirical selection was used. The author’s complete development and mutant-selection history was not reconstructed.

**Fresh recorded-tension search:** Beyond reading the previous reviews, I searched current repository review/finding records, the workplan index and semantic history using current D1/D2 identities and relevant predecessor/finding identifiers. I inspected D1 1.22 F-31, D2 1.11 §0.2 and its revision lineage, their ratifications, the core-6.25 closure ledger, and the current P-13 and language-tagging records.

| Records and binding | Recorded status and attribution inspected |
| --- | --- |
| **TE-R09, TE-R20, R-03, R-14, F62-07** | Astra’s ledger records historical closure against core 6.25 and D1 1.20. Current D1 F-31 retains incomplete-history disclosure; core 6.29 introduces acknowledged-unproven archive recovery. Historical synchronous-replica closure is not transferred wholesale to archive mode. |
| **F-D122-01** | The owner ratification recorded by Claude carries the predecessor-label editorial debt to the next D1 revision. |
| **F625-01** | Astra’s ledger records `owner-decided`; D-135, recorded by Claude, retains the D2 unit-cell omission as editorial debt while the explicit definition governs. |
| **TE-R11, TE-R17, V4-12, V4-15** | Astra’s ledger records open propagation, terminal-warrant and exchange obligations. No closure is inferred here. |
| **R-19, R-20, F621-01** | The ledger retains contract-reconciliation, simplification and evidence-oracle debt. This review does not disposition those obligations. |
| **SC-P6-01** | The ledger records an owner-decided design response with operational qualification still required. |
| **F-P13S1-RUN-01; language-tagging cost** | Claude’s records retain open transfer-timeout and capture-performance concerns with limited empirical coverage. Their reported timings were not independently verified. |

D2 §0.2 assigns recovery to D3/D4. Within the searched scope, I established no additional unraised D1/D2 tension that changes this bounded implementation verdict. That statement does not close the recorded obligations above.

No suitable connected issue-search tool was available. A fresh native GitHub issue-list query failed with `error connecting to api.github.com`; external issues remain unsearched. Original owner conversations and complete historical evidence chains were not accessed. Asserter attribution follows record contents.

No file was created, edited, renamed or deleted. This message is the review record for the invoking process to save.