# UPMS Slice 1a-core Increment 6 Fifth Repairs Review (Astra)

**Reviewer:** OpenAI family; Codex, based on GPT-6. The supplied invocation specifies `gpt-6-astra`; that deployment identifier was not independently attested.  
**Harness:** Codex CLI, read-only inspection. No subagents, tests, mutants or application execution.  
**Date:** 19 November 2026, America/Chicago.  
**Governing method:** Task `protocol_version`: none; SSDP 7.2.1 applies. Software-implementation review skill used.  
**Independence:** Outside the stated Anthropic author family. This review is not blind and shares model-family and documentary dependencies with the previous Astra reviews.

## 1. Files and hashes

All **eight supplied hashes match**, including a completion recheck.

**Reviewed HEAD:** `fe69f27363b5a3e77e4edb802008531f765ebe4a`  
**Comparison baseline:** `d0f92ba22749fcacc3ff0ba9ed6ea37b8e563515`

Paths are repository-relative. `active/` below means `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `11706238f0677d2e5b9cdd20537152bc08c36c25c72ebbed7f34ce81e76ab3e2` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `active/UPMS_Review_Request_Slice_1a_Core_Increment_6_Fourth_Repairs.md` | `cb7bdafa0aad73d237f65dd76fac345479ac3ee7f0fca4bdecbc74120d094056` |
| `active/UPMS_Slice_1a_Core_Increment_6_Fourth_Repairs_Astra_Review.md` | `d3a0c140b32741e4d11dbfeaf4a9dd3ffbef0c241f1ecc8b786d23fd2af01067` |
| `src/upms/README.md` | `72390c1513c67f6581137c44b1879fd356f639ea2293985da77ab88a7d933200` |
| `src/upms/restore.py` | `1c035adffb67ba97f1626a13ef8c5cd3f8f96e1004e36393bfb9366610685c10` |
| `src/upms/logged.py` | `76497e5198f0c0087d9366b462c5be78f7a3252e20f7bc99803173d8b2b420a5` |
| `tests/test_restore.py` | `abdff52cfa672877356fd7d6b171934c3763b57efab1c1db7e9d4a809ba1f278` |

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
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_Gate0_Probe_P13_Stage1_2026-11-19.md` | `72392dcc3cedecdc44093351da377ad31d913910b6e9c387c5a0bb836520cdc6` |
| `active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |

The inspected dependency paths in `committer.py`, `backup.py`, `archive.py`, `bootstrap.py` and `authz.py` are unchanged from the baseline. Under `src/` and `tests/`, only the four supplied implementation, documentation and test files differ.

## 2. SERIOUS CHALLENGE

### SC-R6A-01 — Sustained; high; D4; excluded from the library claim

**Locations:** D4 0.48 §§4.2, 14.4–14.6 and 15; `archive.py:522–524`; `bootstrap.py:30–32,53–60`; `authz.py:56–62`; README I-52.

**Concrete counterexample:** Machine loss removes the credential-verification server key. The archive restores credential HMACs but does not restore that key. Possession of the original credentials consequently does not establish authentication on the restored instance.

**Bounded repair:** At D4, specify verifier-key recovery or recovery-kit-authorized credential replacement, including service credentials and invalidation.

**Disposition:** Open. The existing library exclusion remains adequate: owner identities, confirmation callbacks and surviving-log-in-place assertions are trusted caller inputs. A library-level P-13 report must declare those assumptions and must not claim authenticated machine-loss recovery.

No new Serious Challenge to D1, D2 or D3 is established.

## 3. Findings and repair assessment

### F-R6U-01 — Closed within the stated serialization scope

**Locations:** `logged.py:125–128`; `restore.py:682–715,730–754`; README I-50.

The lock is acquired before R’s first lookup and remains held until N’s delivery returns or raises. Both manifestations in the fourth review are removed for calls sharing the same `LoggedOperations` object:

1. **Absent-entry observation followed by a concurrent committed row:** B cannot enter its resolution while A holds `resolution_lock`. B therefore cannot insert N’s row between A’s entry lookup and row lookup.
2. **Absent-child observation followed by concurrent submission:** B cannot construct N while A is paused before `_reissue()`. After A completes, B finds N’s entry and takes entry-based completion without rebuilding its arguments.

The lock order on the inspected paths is `resolution_lock` → `ops._lock` → committer lock where needed. The new lock is distinct from the non-reentrant operations lock. No inspected built handler acquires `resolution_lock` while holding `ops._lock`; the repair introduces no corresponding lock cycle. The context manager also releases the resolution lock on exceptions.

The row query now requires `log_position IS NULL`. It preserves F-R6T-01’s unlogged terminal-result delivery and excludes logged rows from that direct-return branch.

The filter-removal mutant is equivalent **for the stated serialized resolution schedules**: another resolution cannot create a logged N between these observations. This does not establish equivalence under arbitrary external submission of the preallocated child identity, helper bypasses or multiple operations objects.

The per-object limit in I-50 is explicit and sufficient for the requested library review. It does not establish process-wide serialization independently of that object ownership.

### F-R6V-01 — Low, nonblocking: the overlap test does not establish that B reached the contention boundary

**Location:** `tests/test_restore.py:620–630`, particularly `b.start()` and `b.join(1.0)` at lines 624–625.

**Concrete counterexample to the test’s discrimination, derived from source and not executed:**

1. Remove the resolution lock.
2. A reaches the patched `_reissue()` and starts B.
3. B is not scheduled into `restore.resolve()` during the one-second join.
4. A resumes and completes N.
5. B then runs sequentially, finds N’s entry and returns the same result.
6. Every assertion at lines 631–635 passes despite the missing lock.

The author’s reported killed mutant is compatible with this counterexample: a particular run can kill the mutant without the test guaranteeing that schedule on every run.

**Bounded repair:** Add explicit synchronization that observes B reaching the real lock-acquisition boundary while A remains paused, and assert the intended contention before releasing A. Preserve the production resolution and child-delivery paths. Ensure worker completion is checked and cleaned up.

**Why nonblocking:** The implementation’s exclusion follows directly from the whole-call lock and the inspected acquisition paths. This finding limits the strength of the test evidence; it supplies no counterexample to the repaired implementation within its declared scope.

The test does target the related absent-to-concurrent-submission boundary. It checks equal result identities, no recorded exceptions, a committed child outcome and N’s log decision. It does not directly reproduce the earlier pause between N’s canonical commit and decision; that trajectory is excluded by the same lock and is supported separately by the retained interrupted-child tests.

## 4. Disposition of earlier findings

“Closed” denotes removal of the stated counterexample by source inspection, or retention of an applicable prior closure. It does not mean independent runtime requalification.

| Item | Disposition |
| --- | --- |
| **SC-R6A-01** | **Open at D4; library exclusion retained.** Authenticated machine-loss recovery remains unestablished. |
| **F-R6A-01** | **Prior closure retained.** Unresolved-position guards and scope-based admission remain. |
| **F-R6A-02** | **Prior closure retained.** Stored R delivery and startup retain implied-disposition completion. |
| **F-R6A-03** | **Prior closure retained.** Owner authorization, changed-argument conflict and repeated-target handling remain. Identical overlapping calls are now serialized. |
| **F-R6A-04** | **Prior bounded closure retained.** Grant validation and the built-processor restrictions are unchanged. |
| **F-R6A-05** | **Prior undeployed-schema closure retained.** No migration-compatibility claim is added. |
| **F-R6A-06** | **Prior closure retained.** Restore framing and authentication checks are unchanged. |
| **F-R6A-07** | **Prior closure retained.** Visibility-before-containment behavior is unchanged. |
| **F-R6A-08** | **Prior closure retained.** Unsupported known committed outcomes still stop restore instead of becoming unknown outcomes. |
| **F-R6R-01** | **Closed.** `_torn()` retains rejection of an oversized complete length header. |
| **F-R6R-02** | **Closed within scope.** Logged N uses its entry; serialized delivery prevents the overlapping absent-child rebuild. |
| **F-R6R-03** | **Closed.** N’s identity remains derived from R’s logged state, including receipt-only R. |
| **F-R6R-04** | **Closed.** Replay checks canonical outcome evidence before classifying an entry as unknown. |
| **F-R6S-01** | **Closed within scope.** Logged N completes through its entry; the overlapping bypass identified in F-R6U-01 is removed. |
| **F-R6S-02** | **Prior bounded closure retained.** Restore-unresolved `archive_copy` entries stop the writer before lock-file creation or target/copy work. |
| **F-R6S-03** | **Closed within scope.** Pending N reaches entry-based completion; restore-unresolved N is refused by position. |
| **F-R6T-01** | **Closed.** An unlogged terminal N returns its original stored result without rebuilding against a later permission revision. |
| **F-R6U-01** | **Closed within I-50’s shared-operations-object guarantee.** Both reported overlap schedules are excluded. |

## 5. Decision and coverage

**PASS for increment 6 within its stated scope.**

Increment 6 is fit to support a **library-level full P-13 probe**, with SC-R6A-01’s trusted-caller assumptions declared and the probe using one shared operations object for resolution calls. F-R6V-01 is nonblocking evidence debt.

I checked:

- All supplied hashes, their stability at completion, the baseline diff and the relevant authority bindings.
- Whole-call lock coverage, acquisition order, exception release and the built handler paths.
- Both F-R6U-01 schedules.
- R’s authorization, idempotency, implied disposition and receipt-only recovery.
- N’s absent, unlogged-terminal, logged-pending and logged-terminal branches.
- The new overlap test and retained sequential and interrupted-child tests.
- Unresolved-position admission, known-outcome replay, damaged-log handling and the backup writer’s unresolved-inventory guard.
- The changed shared `LoggedOperations` constructor and its implications for increments 1–5.

No new implementation regression was established on those inspected paths. The existing operations lock and ordinary log-first behavior are unchanged; the added lock surrounds restore resolution only.

The author’s **302 tests, OK**, including **33 restore tests**, and mutant outcomes remain **author-reported evidence**. I did not rerun them or inspect their raw execution records. This PASS is a bounded source-review decision, not a completed P-13 result, runtime qualification of all increments, Gate 0 passage, authority ratification or deployment authorization.

## 6. Disclosures and fresh recorded-tension search

**Material findings:** F-R6V-01 is a new, nonblocking test-discrimination finding. F-R6U-01 is closed within scope. SC-R6A-01 remains open. No new empirical scientific finding was produced. Materiality was assessed against durable acknowledgment, preservation of request identity, recovery semantics and the strength of evidence supporting those claims.

**Realized results:** I produced hash, diff and source-search observations and this review record. I ran no tests, mutants, restores or probes. I reviewed narrative test outcomes and recorded P-13 stage-1 and language-tagging observations, not their raw runs. Runtime durability, restored-state equality at the corpus envelope, cloud behavior, timing and process-failure recovery were not independently evaluated. This record supplies bounded review evidence for subsequent gate work.

**Variants:** I compared **two implementation source states**, the baseline and submitted repair. I also reasoned about the **two named mutant transformations** and alternative execution schedules, including the delayed-B schedule above. I created and executed **zero implementation or experimental variants**. No held-out data or empirical selection was used. The author’s complete development and mutant-selection history was not reconstructed.

**Fresh tension search beyond the previous reviews:** I searched the current workplan index, semantic history, finding/probe records and closure ledger using D1/D2 revision identities, D1 F-31, recovery/restore terms and predecessor findings including TE-R09, TE-R20, F62-07, SC-P6-01, F625-01 and F-D122-01. I read the relevant current owner clauses and ratifications, D2’s recorded revision lineage, the core-6.25 ledger entries and current P-13/language-tagging records.

| Records and binding | Recorded status and attribution inspected |
| --- | --- |
| **TE-R09, TE-R20, R-03, R-14, F62-07** | Astra’s ledger records historical closure against core 6.25 and D1 1.20. Current D1 1.22 F-31 retains incomplete-history disclosure. Core 6.29 and D4 0.48 distinguish acknowledged-unproven archive recovery from synchronous-replica guarantees; the historical closures are not transferred wholesale to archive mode. |
| **TE-R11, TE-R17, V4-12, V4-15** | Astra’s ledger records open type-specific propagation, terminal-warrant and exchange obligations. This review does not close them. |
| **R-19, R-20, F621-01** | The ledger retains contract-reconciliation, simplification and evidence-oracle debt. Their recorded limitations remain. |
| **F-D122-01** | The D1 ratification, recorded by Claude as the owner’s decision, carries the predecessor-label editorial debt to the next D1 revision. |
| **F625-01** | The ledger records `owner-decided`; D-135, recorded by Claude, retains the D2 unit-cell omission as editorial debt while its explicit definition governs. |
| **SC-P6-01** | The ledger records an owner-decided design response with operational qualification still required. No runtime-context qualification follows from this restore review. |
| **F-P13S1-RUN-01; language-tagging cost** | Claude’s records retain open transfer-timeout and capture-performance concerns with limited empirical coverage. These bear on the eventual probe and qualification; their timings were not independently verified. |

D2 §0.2 assigns recovery structures and product behavior to D3/D4. Within the searched scope, I established no additional unraised D1/D2 tension that changes this bounded verdict. The recorded obligations above remain subject to their own dispositions.

No suitable connected issue-search tool was available. A fresh native GitHub issue-list query failed with `error connecting to api.github.com`; external issues remain unsearched. Original owner conversations and complete historical evidence chains were not accessed. Attribution above follows record contents, not independently verified human or agent identity.

No file was created, edited, renamed or deleted. This message is the review record for the invoking process to save.