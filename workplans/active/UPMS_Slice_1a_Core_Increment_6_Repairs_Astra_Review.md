# UPMS Slice 1a-core Increment 6 Repairs Review (Astra)

**Reviewer:** OpenAI family; Codex, based on GPT-6. GPT-6 Astra is the model specified by the supplied invocation; that deployment identifier is not independently attested here.  
**Harness:** Codex read-only tools; no subagents, tests, mutants or application execution.  
**Date:** 19 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-design skill applied for independent implementation review.  
**Independence:** Outside the stated Anthropic author family. This review is not blind and shares model-family and documentary dependencies with the preceding Astra reviews.

## 1. Files and hashes

All **17 supplied hashes match**, checked again at completion. Comparison baseline: `26fddc1`; inspected HEAD: `6793aa6058ce68653a35838b7e55ebc528fdf0b5`.

Paths are repository-relative. In the tables, `active/` means `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `11706238f0677d2e5b9cdd20537152bc08c36c25c72ebbed7f34ce81e76ab3e2` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `active/UPMS_Review_Request_Slice_1a_Core_Increment_6.md` | `7428a68c37a81b45336a8fbbc0c56ebd05129d129155c0e38e3e74a9623bf366` |
| `active/UPMS_Slice_1a_Core_Increment_6_Astra_Review.md` | `3f52488351a24acd49070daa9637abc822761278987794b561ed894963437b16` |
| `src/upms/README.md` | `d397ba5f326653553165c56d3905687d21b6419af5742071e72a6b00c90f5f7e` |
| `src/upms/restore.py` | `b3896bf169914db009bd659f526243e2efa0426d1334be26a6ef9c73ac9490e1` |
| `src/upms/logged.py` | `b8c91a98781779a2d3e048461fbf8dadaadfff6d01a191dfe92b95e5b22f4418` |
| `src/upms/authz.py` | `e6d9ce5e072bbd82b72e2a0de3a6f0c67dd0faa78296102628550ddc39df13be` |
| `src/upms/sessions.py` | `7c3be531c74a947156624a380ae57a7ce60374c67307455092aa2ef690465512` |
| `src/upms/db/migrations/0003_restore.sql` | `87bc314d6fc4ab2469ec143c30d8848778d2fb6c8a2489a461901b7b56de2693` |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` |
| `src/upms/recovery_log.py` | `1827bfbfd15115e593986f7d929631cfc2f35f4680530f964bbdb61303afe83b` |
| `src/upms/capture.py` | `f7a87f9311ae7e801f380b7e747dbbc851696ae7592e7f678c0aace060649882` |
| `src/upms/backup.py` | `b21c2bacd01af70edbad3b5a4fb4f0759751f2371c9ecff5d34dc5f48ab6ae67` |
| `tests/test_restore.py` | `f4ca52a5f83baba2409caacd6b73762fdc54916445d61ad8f04091c00987261b` |
| `tests/README.md` | `25ac7586e624c9595db288e1cfa569ae307b1c82a3cc2dca4735bab17cebe000` |

Additional authority, source and evidence bindings:

| File | SHA-256 |
| --- | --- |
| `active/UPMS_Review_Request_Slice_1a_Core_Increment_6_Repairs.md` | `701ae5c84a2d6ecd4b9294830deac64bbe14a652a0af18ae5c45dd03855865ba` |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `active/UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` |
| `active/UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md` | `0f0a31708402535e01ee730b5bc0b99df4c0163c7fac4f1f57f643de7a9a9759` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `src/upms/bootstrap.py` | `eae17ba4dc658c8dc481a7c3bc06761959fac02f272abc3f3f52fd9e397c5430` |
| `src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` |
| `active/UPMS_Gate0_Probe_P13_Stage1_2026-11-19.md` | `72392dcc3cedecdc44093351da377ad31d913910b6e9c387c5a0bb836520cdc6` |
| `active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `active/UPMS_Slice_1a_Core_Increment_5_Ninth_Repairs_Astra_Closure_Check.md` | `c5c102509a6674a0155c23bcad33b1485f9fb7213eddb88a447c12afd4a68097` |
| `active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `history/SEMANTIC_EVOLUTION.md` | `74fcf27326af2fcc060934d9b0475074c0838046b9d7ed40bc24d6cb8badb91b` |
| `workplans/README.md` | `5af2d8f27e648126d8c3a169c9efbc7742f4c897eb8cc65de83026b8bf936fe1` |

## 2. SERIOUS CHALLENGE

### SC-R6A-01 — Sustained, high, D4; adequately excluded from the library claim

**Locations:** D4 0.48 §§4.2, 14.4–14.6 and 15; `bootstrap.py:30–32,53–60`; `archive.py:522–527`; `authz.py:56–62`; implementation README I-52/F-R6-01.

The counterexample remains: after machine loss, the archive restores credential HMACs but not their verification key. Possessing the original credential does not enable verification with a replacement key.

The revised README honestly identifies `owner` arguments and confirmation callbacks as trusted library inputs standing in for re-authenticated direct entry. **That is sufficient to bound this implementation review**, provided it remains explicit in probe reporting. It does not repair or waive the accepted D4 authentication requirement.

**Required upstream disposition:** Specify verifier-key recovery or recovery-kit-authorized credential replacement, including service credentials and invalidation. No new D1/D2 challenge is established.

This challenge alone does not force NO-PASS for the narrowed library. The concrete implementation findings below do.

## 3. Findings

These are source-derived counterexamples, not executed reproductions.

### F-R6R-01 — High, blocking: an impossible frame length is accepted as a torn tail and can produce a false proof

**Locations:** `restore.py:196–203,219–226`; `recovery_log.py:33–35,151–162`; `tests/test_restore.py:235–252`.

**Contract:** D4 §14.4 step 2; revised I-45; F-R6A-06’s refusal of unsupported damage.

**Counterexample:**

1. Archive A ends at authenticated position P.
2. The surviving in-place log contains A’s prefix followed by later complete frames.
3. Damage the first later frame’s four-byte length header to `0x00100001`, one greater than `MAX_ENTRY_BYTES`.
4. Supply that surviving log to `begin()`.

`read_frames()` stops at the oversized length and returns only the prefix through P. `_chain(..., torn_tail_allowed=True)` sees that every *returned* frame authenticates and ignores the remaining bytes. `prove()` sees equal archive and surviving prefix lengths and returns `proven=True`.

The writer rejects oversized entries before framing them. This complete, impossible header is therefore not a partial append of an admissible frame. Later bytes have been discarded as though they were an ordinary torn tail.

**Bounded repair:** Distinguish invalid framing from an incomplete final frame. At minimum, reject a complete length header exceeding `MAX_ENTRY_BYTES`; retain support for an incomplete header or incomplete frame with an admissible length. Add the damaged-length-header case after the archive head. Full corruption recovery is unnecessary.

The original complete-frame MAC-failure counterexample is repaired; the broader damage-refusal claim is not yet closed.

### F-R6R-02 — Medium, blocking regression: retrying a successful reissue changes the child request’s arguments

**Locations:** `restore.py:678–707`; `committer.py:418–424,489–495`; `tests/test_restore.py:425–436,508–520`.

**Contract:** D4 §§6.2 and 14.4 step 3: a same-argument retry of resolution R returns R’s result; the reissued request has its own stable identity.

**Counterexample:**

1. Resolve an unresolved permission operation with `choice="reissue"` and request identity R.
2. The reissued request N is submitted with `expected_revision=k` and commits revision `k+1`.
3. Retry R with exactly the same arguments and identity.

The repaired identity routing now correctly retrieves R’s stored result. It then unconditionally calls `_reissue()` again. `_reissue()` reads the current revision, now `k+1`, and submits N with that changed `expected_revision`.

N’s identity is unchanged but its argument digest differs. The committer raises `idempotency_conflict`, so the unchanged retry of R fails instead of returning its established result. This requires neither a crash nor concurrent work.

**Bounded repair:** Keep replaying R separate from delivering/retrying N. Return R’s established result on retry. If the convenience API also retries N, reuse N’s original logical arguments and preconditions once N exists; never rebuild them from current state. Exercise an immediate identical retry after successful reissue and a retry after intervening permission changes.

The test for changed arguments under R closes the original F-R6A-03 example but misses this same-argument regression.

### F-R6R-03 — Medium, blocking: a restored resolution receipt causes `KeyError` on reissue retry

**Locations:** `restore.py:363–365,381–388,690–694`; `committer.py:312–315`.

**Contract:** D4 §14.4 step 3: when the original result is missing after restore, return its receipt and identify the missing result; never require reconstructed result content.

**Counterexample:**

1. Archive A predates a committed `restore_resolution` R with `choice="reissue"`.
2. A surviving log includes R’s commit and its old entry’s disposition.
3. Restore A with that log.
4. Retry R using its original identity and arguments.

Replay recreates R’s missing result as a receipt containing `outcome`, `result_ref` and `created`. `open_result()` adds `result_missing_since_restore`. The receipt has no `reissue_request` field.

`resolve()` nevertheless evaluates `r.result["reissue_request"]` and raises `KeyError`. The required receipt is not returned.

**Bounded repair:** Treat receipt-only results as valid terminal retry results. Do not drive child execution from fields that may have been lost. If explicit continuation of the reissue is supported, obtain its preallocated identity from R’s logged state and preserve the ordinary child-request identity rules separately. Add the pre-resolution-archive/later-resolution-log trajectory.

This is another consequence of the changed known-request routing, distinct from the digest conflict above.

### F-R6R-04 — Medium, bounded unsupported-input defect: missing handlers bypass recorded outcome evidence

**Locations:** `restore.py:418–427`; implementation README I-48/I-51, lines 134–137.

**Contract:** D4 §14.4 step 3 decides an entry without a log decision from its canonical outcome row. Revised I-51 promises refusal when a committed effect cannot be re-established.

**Counterexample:** An otherwise admissible archive contains an operation E of a recognized log kind without a restore handler, such as `tombstone`, and E’s readable committed idempotency row. Its copied log prefix lacks E’s decision.

`replay()` takes the `d is None and handler is None` shortcut before looking for the row. It labels E unresolved despite the recorded committed outcome. The restore can finish with E’s scope contained instead of applying the promised whole-instance refusal. An attempted owner resolution then encounters the existing row and cannot resolve this manufactured “unknown outcome.”

This concerns the unsupported-kind input boundary expressly described by I-51; it is not a claim that the current implementation ordinarily generates tombstone operations.

**Bounded repair:** Consult recorded outcome evidence before classifying an outcome as unknown. Refuse a known committed effect that cannot be re-established. Alternatively, explicitly refuse restores containing unsupported kinds. No tombstone implementation is required.

Also reconcile `restore.py:36–37`, whose module description still says application failures become unresolved.

## 4. Disposition of the preceding review

“Closed” below means the original counterexample is removed by source inspection, not independently established by runtime evidence.

| Item | Disposition |
| --- | --- |
| **SC-R6A-01** | **Open at D4; scope exclusion accepted.** The README accurately limits this increment to a trusted-caller restore library. Authenticated machine-loss recovery remains unestablished. |
| **F-R6A-01** | **Original counterexample closed.** Both pending-position guards prevent execution; new scope-less requests use their result scope, and stored logged requests use their entry scope. Restore-operation scope exemptions do not bypass the position guards. |
| **F-R6A-02** | **Original counterexamples closed.** Start-up completes committed implications; `_stored()` completes them before returning. Both pre-decision and post-decision retries reach that mechanism. The added test exercises interruption at `after_commit`, with retry and restart. |
| **F-R6A-03** | **Original authorization and changed-identity counterexamples closed; repair introduces unresolved retry regressions.** See F-R6R-02 and F-R6R-03. |
| **F-R6A-04** | **Closed within the built processor scope.** Grant fields are exact, values are Boolean, the logged grant is reconstructed, unknown processors are rejected, and grant letters require literal `True`. |
| **F-R6A-05** | **Closed for the undeployed schema.** Uniqueness covers only sessions not ended; fork lookup prefers the open session. The added test checks replacement and resumption, but not fork selection. Editing migration 3 in place does not establish compatibility with databases or archives carrying its former digest. |
| **F-R6A-06** | **Partially closed.** Complete-frame authentication failures, archive trailing bytes and manifest-length mismatch are rejected before restore writes. Invalid framing can still become a false proof: F-R6R-01. |
| **F-R6A-07** | **Closed.** A write-only session receives indistinguishable refusal for contained and absent scopes. Ordinary write-without-read behavior outside containment remains permitted. |
| **F-R6A-08** | **Original decided-entry reopening defect closed.** Unsupported decided commits now leave the instance closed. The no-decision/known-row branch still contradicts the narrowed I-51 claim: F-R6R-04. |

## 5. Evidence and regression limits

I read all **26 test methods** in `tests/test_restore.py`, the repair diff against `26fddc1`, and the relevant unchanged committer, recovery-log, backup, archive, authorization and capture paths.

The narrowed mapping accurately distinguishes the 11 compared tables, missing surviving-result coverage, service-principal review refusal, archive timing relative to disposition, and the `Prefix` committed-row case. The remaining limitations matter:

- Reissue coverage stops after its first successful invocation.
- The new framing test damages a frame’s MAC, not its length header.
- Unsupported replay coverage supplies a commit decision; it does not exercise a canonical outcome without that decision.
- Exception hooks are not process-kill or power-loss evidence.
- The surviving-log helper supplies copied bytes and an in-place assertion; it tests the trusted-input branch, not physical provenance of the witness.

**295 tests, OK**, and the killed mutants remain **author-reported results**. I did not inspect raw execution records or reproduce them. Killing mutants that undo individual repairs does not establish interactions or omitted trajectories.

I make no blanket no-regression claim for increments 1–5. The changed grant and session logic appears consistent with the inspected callers; F-R6R-02 and F-R6R-03 are concrete regressions in increment 6’s resolution wrapper.

## 6. Decision and P-13

**NO-PASS for increment 6 within its stated scope.**

F-R6R-01 permits damaged input to open as proven. Independently, F-R6R-02 makes a normal identical retry fail after successful reissue, and F-R6R-03 prevents returning a restored receipt.

**The submitted increment is not yet fit to support the full P-13 probe as a reviewed implementation.** Its library interfaces provide the intended unproven/acknowledged and surviving-log branches, but the findings above remain.

SC-R6A-01 need not prevent a future **library-level** P-13 exercise using explicitly declared trusted-caller assumptions. Such an exercise cannot establish authenticated recovery after machine loss. That stronger claim still requires D4 disposition and implementation.

The stage-1 P-13 report explicitly excludes destruction, operational restore, the surviving-log repeat and total restore time. Its reported cloud round trip cannot substitute for those remaining observations. Its open transfer-timeout finding and the separately recorded language-tagging cost limitation also remain relevant to planning and interpreting the full probe.

This review accepts no implementation, passes no gate and authorizes no deployment.

## 7. Disclosures for this review

**Material findings:** SC-R6A-01 remains open; F-R6R-01 through F-R6R-04 are this review’s material implementation findings. Materiality rests on truthful recovery proof, historical-outcome classification and stable retry semantics. No new empirical scientific finding was produced.

**Realized results:** I produced read-only hash, diff and search observations and this review record. I ran no tests, mutants, restores or probes. I reviewed the author’s narrative reports of test results, P-13 stage 1 and language-tagging timings, but not their underlying raw execution records. I did not independently assess throughput, restore time, provider behavior, fault durability or complete table equality. This is bounded implementation-review evidence.

**Variants:** I compared two source states—the predecessor and submitted repair—and considered multiple documentary counterexamples. I created and executed **zero implementation or experimental variants**. No held-out data or empirical selection was used. The author’s complete mutant, development-run and repair-selection history was not reconstructed.

**Fresh recorded-tension search:** Beyond the preceding review, I searched current repository authority records, the workplan index, semantic history, closure-ledger entries, item-level closure material and newly recorded findings for the current D1/D2 owners, their recorded predecessors, F-31, recovery/history claims and relevant finding identifiers.

| Binding or record | Entries and attributed asserters inspected |
| --- | --- |
| D1 1.22 F-31; historical recovery findings **TE-R09, TE-R20, R-03, R-14, F62-07** | The Astra ledger records closure against its older bound core. Current core 6.29 and its owner ratification, recorded by Claude, explicitly distinguish proven recovery from acknowledged unproven recovery. I did not transfer the older synchronous-copy claims unchanged to archive mode. |
| **F-D122-01** | Owner ratification, recorded by Claude, carries Astra’s D1 predecessor-label debt to the next revision. |
| D2 1.11 §2, **F625-01** | Astra’s ledger and owner D-135 retain the omitted-unit editorial debt; the explicit definition governs. |
| **TE-R11, TE-R17, V4-12; V4-15** | Astra’s ledger records open scope; owner D-148/D-149, recorded by Claude, defer propagation/terminal-warrant and exchange capabilities. Deferral is not technical closure. |
| **R-19/R-20; F621-01** | The ledger records closure obligations; the item-level record and increment-5 closure account record bounded successor dispositions. I did not independently reconstruct their complete histories. |
| **SC-P6-01** | The ledger and ratification record the owner-decided context-mode response and retain operational qualification obligations. This review contributes no such qualification. |
| Language-tagging cost and **F-P13S1-RUN-01** | Claude’s 19 November records retain open D4/performance concerns. They are reported observations, not independently verified findings against D1 or D2. |

D2 1.11 §0.2 assigns recovery structures and behavior to D3/D4. This review does not qualify its retrieval methods. No additional unraised D1/D2 tension changing this bounded verdict was established in the inspected material.

No suitable connected issue-search tool was found. A fresh GitHub issue query failed with `error connecting to api.github.com`; native external issues remain unsearched. Original owner conversations, external integration repositories and complete historical evidence chains were not accessed. Asserter identities above follow record contents.

Memory supplied review-discipline guidance only; current authority and counterexamples were checked against repository files. **No file was created, edited, renamed or deleted.** This message is the review record for the invoking process to save.

