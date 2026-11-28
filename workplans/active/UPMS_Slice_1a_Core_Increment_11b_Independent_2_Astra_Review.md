# UPMS Slice 1a-core Increment 11b Review, Independent Round Two (Astra)

28 November 2026 · independent delta review · read-only

**Recommendation: NO-PASS for increment 11b at `f5386cb` under the currently accepted authority.** The three round-one counterexamples are technically repaired. However, F-I11B-01 now depends on an unratified public-contract extension to `discover`. One new low-severity refusal inconsistency remains. The whole-suite run was incomplete when inspected.

**Reviewer and harness:** GPT-6-based Codex, OpenAI family; “Astra” is the requested review label. This session does not expose a more specific backend identifier. Review used local shell inspection and Python probes. No subagents, database, or daemon were started; no repository files were changed. This review is outside Claude’s author family. Shared specifications, fixtures, tokenizer and implementation dependencies remain common-mode limitations.

**Governing method:** no task-specific `protocol_version`; SSDP 7.2.1 applies through the software-implementation skill.

**Subject:** `a6662e779411ca927c7ae7558f7ada5c7bc9b109..f5386cb8475cd9119b18d76ca2e19fdcb8d6d562`. Both the round-one subject and accepted base `fdf9689` are ancestors of the candidate. The candidate worktree was clean; inspected source and test files matched their committed bytes. This review does not reopen 11a.

## SERIOUS CHALLENGES and authority dependencies

**No new SERIOUS CHALLENGE.**

The compact `plan_ref` mechanism is an appropriate repair: it preserves the recorded filters without putting their variable-length representation into the recovery envelope. Its implementation does not establish authority for the new API.

D4 0.58 §10.7 specifies `discover{filters}`. D-187 and D4 §10.1 specify **search** re-issue. I-211 correctly acknowledges that extending this to discovery requires owner ratification. Consequently, the present recommendation **depends on that ratification**; technical closure of the original envelope defect is not accepted-contract closure.

The bounded D4 revision should specify:

- accepted arguments, ownership, plan kind and refusal precedence;
- current-snapshot/current-eligibility recounting, first-page restart and a new plan;
- task attribution and charging through the ordinary release path;
- reference lifetime and re-issue provenance;
- recovery sizing and applicable evidence rows, including CM-7.

**Provenance needs an explicit decision.** `discover.record_plan`, lines 199–208, records a fresh root but no `reissue_of`. The executed probe confirmed that omission. Search re-issue explicitly records that relationship under D4 §10.1. I recommend retaining the same relationship for discovery; alternatively, the owner must explicitly define the different provenance contract. I do not treat the search-only clause as an already-binding discovery requirement.

Previously recorded dependencies remain:

- **SC-11B-01:** query-less similarity proposals and hub orientation; X31(n)/C-10.7-3 remain unevidenced pending the owner’s ruling.
- **R-33/filter size:** compact recovery arguments do not make an oversized discovery page fit orientation.
- **Owner Questions 19 §3:** other operations’ recovery defects remain outside this delta.

## Disposition of round-one findings

| Finding | Disposition | Independent evidence and limits |
|---|---|---|
| **F-I11B-01 — recovery disappears** | **Original counterexample technically resolved; authority closure pending.** | Replayed the 64-channel-filter case through actual discovery plan/page/recovery construction and envelope sizing, with persistence/count fixtures. A complete page measured 612 tokens; `max_content: 1` produced a retained recovery in a 149-token envelope. Following it assembled a complete page with identical normalized filters. These are assembly results, not a fresh database release test. |
| **F-I11B-02 — excluded records omitted from unknown structure** | **Resolved within the reviewed scope.** | Actual `count` returned unknown-structure `0` for a processed control, `1` for its excluded record and `1` for a position between published A ranges. An unrelated exclusion contributed nothing; without an embedding policy, the exclusion did not create an embedding obligation. These probes controlled eligibility, publication and database inputs. |
| **F-I11B-03 — deadline overrun reported complete** | **Resolved within the reviewed scope.** | With an event-only filter excluding coordination scanning, crossing the deadline during classification produced lower-bound counts and `{scope: null, part: counts, reason: work_budget}`. A 300-span fixture stopped at the loop checkpoint and reported the scope-specific `counts` part. |

For F-I11B-03, the final check is conditional on `not skipped`. Thus I-211’s “on every path” wording is broader than the literal implementation: already-partial paths do not receive another final check. That does **not** recreate the finding; those paths already report incomplete execution. No strict preemption or production-time bound was established.

## New finding

### F-I11BR2-01 — Low: malformed filters bypass the promised re-issue refusal reason

**Location:** `src/upms/discover.py:47`, preceding the `plan_ref` exclusivity check at lines 58–60; proposed behavior in I-211 and the round-two request §1.

**Concrete counterexample, executed:**

```python
discover.check({
    "plan_ref": "<well-formed 26-character identifier>",
    "filters": {"bogus": []},
})
```

Actual result:

```json
{"error":"plan_invalid","reason":"filters"}
```

The same reference beside `filters: {}` returns:

```json
{"error":"plan_invalid","reason":"plan_ref"}
```

The proposed contract says a reference beside filters is refused as `plan_invalid/plan_ref`. `_filters` runs first and can instead return `filters`, `filter_time` or another filter-specific reason.

**Impact:** inconsistent public refusal semantics. This does not reveal plan existence: it happens before lookup. It is not independently a material confidentiality blocker.

**Bounded repair:** check the `plan_ref` shape and incompatible-argument presence before parsing filters. Add a malformed-filter companion case and assert the same refusal for own, absent and foreign references.

## `plan_ref` assessment

| Requested check | Result |
|---|---|
| **Ownership** | Lookup is tenant-qualified and requires both principal and session equality. Controlled probes through the actual dispatch predicate refused foreign-session and foreign-principal plans before recording a new plan. |
| **Plan kind** | A search plan is refused; only `operation == "discover"` passes. |
| **Refusals read alike** | Absent, foreign-session, foreign-principal and wrong-kind plans returned identical `plan_invalid/plan_ref` errors. Malformed references and valid-filter companions also did. F-I11BR2-01 qualifies the broader argument-combination claim. |
| **Fresh execution** | Re-issuing a fixture recorded at position 5 recorded and counted a new plan at current position 99. Offset starts at zero; the old projection fingerprint is not reused. |
| **Task attribution** | Recovery carries the request’s `task_ref`; following it passes that reference to ordinary delivery. A manually supplied re-issue uses its current request’s task context, as search does. Fresh allowance debiting was not independently database-tested. |
| **Envelope fit** | Six task-reference shapes—Latin, emoji, newline, quote, space-separated text and backslash—each reached 32 serialized reference tokens. Across 100 identifier pairs per shape, every recovery remained present; the largest envelope was **188 tokens**, below 256. Ten-digit remaining-allowance values were included. This is bounded empirical evidence, not exhaustive enumeration. |
| **CM-7** | Pinned-tokenizer measurements: configuration 1 tool definitions **1,844 tokens**; configuration 2 **1,870**; procedure **153**. All satisfy 2,000/1,000 limits. |
| **Provenance** | New plan and fresh root are recorded; `reissue_of` is absent. Resolve this explicitly in the proposed D4 contract. |

The count repairs operate on the already-selected eligible spans. The exclusion set is used for membership checks and is not itself reported. No new eligibility disclosure was found in the inspected delta.

## Evidence assessment

- **Affected modules:** the supplied log ends with **471 tests, OK, exit 0**. Its header is `a6662e7+wt`, not an immutable `f5386cb` identifier. I reviewed it as author-supplied working-tree evidence; it alone does not prove the tested bytes.
- **Mutants:** the supplied record reports **6/6 killed**. Its source-tree digest, `475a3f20667cc60e57ef495957bac17a2bae7b3f875a4a80089cc392ea3293c9`, matches the candidate’s Python/SQL tree using the recorded digest algorithm.
- **Ownership evidence limitation:** `c11b_a1_plan_any_session` removes both the operation-kind and ownership checks. Its intended test includes a search plan but no foreign-session plan. Its kill therefore does not independently demonstrate ownership discrimination. The README acknowledges the missing foreign-session test. Add separate principal/session cases and mutations before claiming database-backed coverage of those checks.
- **Embedding evidence limitation:** the new test inserts `a_unprocessed` directly. It tests consumption of exclusion state, not the complete overlong-input → publication → discovery trajectory.
- **Whole suite:** at **2026-11-28 22:13:59 UTC**, `.dev/logs/wt11b_a1_unix.log` had neither `unix exit` nor a final `Ran …` summary. **It was incomplete and provides no whole-suite pass.**
- I did not rerun the author’s integration suite or mutation campaign.

## Recorded-tension search and required disclosures

I searched active and archived workplans and semantic history using D1 1.22/1.20, D2 1.14/1.11/1.7, F-46, F-54, runtime-cap locators, SC-I11A, SC-R10, F-D122-01 and F625-01, with contradiction, ambiguity, tension and unrealizability terms. This was a locator search followed by targeted reading, not a complete reread of every matching document.

| Record/binding | Recorded status and applicability | Asserter |
|---|---|---|
| Questions 16 §8, Questions 17 and D-191: ordering, absence and valid-time questions | SC-I11A-01–03 remain recorded as open. This delta supplies no closure of those contracts. | Original Astra findings; proposals/status recorded by Claude |
| Questions 16 §11 / Questions 17 §8: core §7.4, D1 F-46.2, eligibility in shared indexes | Competing restriction-tag interpretations remain recorded; no interpretation is ratified by this review. | Claude’s records, attributing a review preference to Astra |
| SC-R10-A/B: context accounting and engine-cap scope | D-186/D-188 record owner dispositions; D-191 subsequently ratifies the identified package, including the per-build cap and stated R13-1 limit. | Owner choices recorded by Claude |
| F-D122-01 / F625-01 | Predecessor-label and quantity-unit editorial debts remain carried in the ratification/review records. | Astra findings and owner dispositions recorded in those records |
| SC-11B-01 | Discovery similarity/hub interpretation remains with the owner. | Claude, explicitly same-family review |

No additional previously unraised material D1/D2 tension was established. The GitHub issue query failed to connect to `api.github.com`; current native issues were not refreshed. Private correspondence was not searched.

**Material findings:** the discovery re-issue remains an unratified D4 extension; F-I11BR2-01 is a new low-severity contract inconsistency. No new empirical scientific or retrieval-quality finding is claimed.

**Realized results and null envelope:** I produced local deterministic probe results and reviewed author test/mutant results as gate evidence. Examined: repair behavior, argument/ownership predicates, plan construction, bounded envelope sizing and MCP definition sizes. Materially unexamined: fresh database/daemon integration, real task debiting, production performance, complete confidentiality behavior, retrieval quality, calibration, full regression and assembled gate qualification. Materiality was judged against eligible-population honesty, budget reporting, executable recovery and authority fidelity.

**Variants:** one submitted implementation was executed; its delta from one earlier implementation was inspected. Probes varied inputs and controlled states, including 600 envelope cases, seven count scenarios and five plan-ownership/kind cases. The page probe was repeated after correcting its comparison to use normalized filters; no product code changed. Six author mutants were reviewed, not rerun. No held-out dataset was used and no implementation was selected from these trials. Earlier author search history is not fully reconstructed.

**Persistence:** this Markdown response is the requested review record. Read-only scope leaves repository persistence to the custodian; no frozen record was edited.

## Files and SHA-256 bindings

`W/` means repository `workplans/active/`; `C/` means `.dev/wt11b/`. Files were read selectively at relevant sections. Authority hashes below match the applicable ratification bindings.

```text
314c0e55777b500b2a3ea491593c90eb1daa59960c7849ee67763b878e60f7fb  W/UPMS_Review_Request_Slice_1a_Core_Increment_11b_Independent.md
a0b7fd749f9f1a7d28115371ef3fdcf78f0fdad959b3c5b1a220d19df3c687d0  W/UPMS_Review_Request_Slice_1a_Core_Increment_11b_Independent_2.md
fe8f63ffccf4cd744f0e6c73e8b5701f174c4d417cfeae6aee3ef1794d82d15e  W/UPMS_Slice_1a_Core_Increment_11b_Independent_Astra_Review.md
4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5  W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md
dea6863cde420e9c1726eeba9fc3d71d8e48e30e2c40f307661efd65b216cf61  W/UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a  W/UPMS_Retrieval_Method_D2_Candidate_1_14.md
2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7  W/UPMS_Architecture_Manual_Review_Candidate_6_30.md
be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda  W/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md
e431d4759c71f2a5ad0173a97c78ef51392880375db0d55d6411df643a9f56a7  W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_58.md
53ba601e5c8a1d73da1053a39e7bc4e6bda79a108ad19e7227b419d35b84bdd2  W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_60.md
33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160  W/UPMS_Owner_Questions_16_2026-11-27.md
4c23be6cbbe9554a2f67f82f36d47c6d5dc75c7500fa7f60bad4bded90278809  W/UPMS_Owner_Questions_17_2026-11-28.md
bec18839173783dafe91741de1a1d71a44abac5e652ae44d171bae8de7b73c4b  W/UPMS_Owner_Questions_19_2026-11-28.md
a1487fd28cb56dece75e4874a76613f46264adb91aa6bb430de59f22d5a83e7c  W/UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md
ea4774d7e5200540d203f7ef3155ac94a4738d9e1e6932db597bdc3bd4c131eb  W/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_9_Astra_Review.md
ac274fdf424670c2392c1584b81e5d6589f3dad5b8b1f1fa3805e15a547880d6  C/src/upms/README.md
ae3dd37f4b5790cc4ec193175ada50b09b23bfc3341b6e49bd37ae2b383834b9  C/src/upms/discover.py
32a89f3ce966b57ebefffb93ba2175a348dcb903e7c35607fd887b6afad520bf  C/src/upms/mcp.py
e202f9acf80a06a0655d943433a013c16221c9e6d84ee9ebfabe9cdaf5c76630  C/src/upms/delivery.py
6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05  C/src/upms/refsize.py
8a33a3228898177e2d9aa98b526bdf2eb368f1e507a24457a937b6f3959c82fe  C/src/upms/ids.py
80bbb40a017bffcae647d6f6e4f8d3fff9914413b53b56e0351de7c5bed5d50d  C/src/upms/errors.py
7143b199fe1aaf7de029ff0fc549830b7938d6e2e4ce893e7b725ef6c27afd91  C/src/upms/search.py
ed4f1bb652a1a84337907706e6066671ba67f294d7b76489475a4e5dc29fd6b0  C/src/upms/reads.py
eaa04703ed6f6731c6561fcfd259fef09ebb704a6adc00674633dd5cc749780c  C/src/upms/daemon.py
e6409ff9701efc0d070dd74e0e07e1e7b0fe3970f204ed42b2d5495c0fd9c452  C/tests/README.md
7301fe6f96af6077c6baf1d7bb0f44c9c1326a672503b24c902125677e5cdecb  C/tests/review_mutants.py
a4ea55c49de952cc034b685955a9d889f75f64d5558000602ff25c1d7d626e47  C/tests/test_increment11b_db.py
affa838692b247276729f43c386ac203a54f01694c9dab6b8b15aeb751784930  C/tests/review_mutants_result_increment_11b_a1.md
e57d3c9abe9bb278ed954ad3e94fa24f5944ccb05370f43fa470ad7d21e3ec05  C/tests/test_skeleton.py
0ac5a72b191b17775b3823db9f1983582a292f7cb47ac3ed47146e7e68122a98  AGENTS.md
e5f5b3e6b6a14c01bf500f816b80b11ee12717e202d47e5b1cccdcb3e375ae60  history/SEMANTIC_EVOLUTION.md
17bbfb35afc1739ceacd7025aea8d35517b76c08fe5517dff93bb5c763185b7d  .dev/logs/i11b_a1_mod.log
b9c8c18b4ae39d0851b9438be6db8c1aff7cb3b8b808da426b97a101adbe4c0f  .dev/logs/wt11b_a1_unix.log
446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d  .dev/downloads/o200k_base/o200k_base.tiktoken
```

The running-log hash binds only the observation timestamp above.

Review-method files: `S/` means `/home/samjin/.codex/skills/software-implementation/`; `M/` means `/home/samjin/.codex/memories/`. Memory supplied review conventions only; current authority was verified locally.

```text
2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620  S/SKILL.md
37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba  S/references/specification-and-implementation.md
ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0  S/references/testing-and-validation.md
7a6261b72934ec7226dd2bc7f22436b07666466e0955fdd6eda05e8c1cc399a1  S/references/workflow-and-workplans.md
5e1371be28dc8a07bde317300ab4778ac7f7146566d8ecb3407aff39a7eeb2cd  M/MEMORY.md
```

