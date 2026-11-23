# UPMS Slice 1a-core Increment 13a Fourth Repairs Review (Astra)

**Reviewer:** Astra, GPT-6, OpenAI family, through the Codex harness.  
**Date:** 23 November 2026.  
**Review status:** Additional, same-family review. Sol and I share the OpenAI family; this is not independent-family corroboration. Shared-model and prior-review anchoring risks remain.  
**Governing protocol:** SSDP 7.2.1.

**Candidate:** `def7a8cb98abc50632fb2cdef2ad130b561ce237`  
**Parent:** `b130c752478a69c4e4bd615744d5b4e7b2ae5942`  
**Worktree / branch:** `.dev/wt13` / `upms-increment-13a`

I inspected the complete six-file delta and relevant authority, callers, delivery, release and inheritance paths. I ran no tests, mutants, implementation programs or database operations, and launched no agents. I created, edited, renamed and deleted no files. The subject worktree was clean at inspection and completion.

## 1. Files and hashes checked

All **16 supplied hashes matched**. The additional canonical authority hashes matched their ratification records.

Exact repository-relative prefixes:

- **W:** `workplans/active/`
- **S:** `.dev/wt13/src/upms/`
- **T:** `.dev/wt13/tests/`

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| W `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| W `UPMS_Review_Request_Slice_1a_Core_Increment_13a_Third_Repairs.md` | `c80bb15cf8b93e14a1fef7832bcd96e2fcd75fb4b9a6f6d8f2e4cf545b56b33b` |
| W `UPMS_Slice_1a_Core_Increment_13a_Third_Repairs_Claude_Review.md` | `effa57c063e8723e6c4f5fd74242d43a1eb4123497ff0e85e4aace02de31ad7f` |
| W `UPMS_Slice_1a_Core_Increment_13a_Third_Repairs_Astra_Review.md` | `3cb1fadf3eb675a4cb31adc9458dfa150c779854a18a30f7e9a65d0d120e145f` |
| `.dev/runs/s13ar4/brief.md` | `039324038156dc9efa13e60c625c644a4156ae41b6796a3e0a7831d8e18149d4` |
| `.dev/runs/s13ar4/report.md` | `854942066cd0227b48ef1a5a77852c6f165c486760f9cb53155c452264006542` |
| S `README.md` | `cc9de40c1ddce58045f2f5fb802180e65149af4e9972368d64b5c0a28f944834` |
| S `coordination.py` | `06e14d8867daa32b518bb2a33d9ebe07860d81a22c1bf7ee984ac1720cd74f9a` |
| S `overview.py` | `d28fa3e6f514c64d21d9b3c8ee76206c806481f395b60600d9dae543cc6d6286` |
| T `README.md` | `ea42434af81462861d9dd3c4819656aa944b37d9dff8355c37c73739a6c750b6` |
| T `review_mutants.py` | `cc5e94d377e4f2cc9511c2ca659ddf69f9ece20fe1ee51af2940e60385764a44` |
| T `test_overview.py` | `824b705853a9035f0b2c9a1e6251e25ab6364789b33613402ad3cbe1bdd99763` |
| S `reads.py` | `2b5a88b789abf1de65f4ff4f1f131baa302ca3c9c5aafa467f5a4f736b1122ce` |
| S `release.py` | `2eebf734c6b04a595aa4c5eeeb0b340a091f5d83df8a93111cb66b6e8e6f5947` |
| S `capture.py` | `a9b19ae85fd7ab6d993fc2d70aba796e6b0e9541c850d0c35b8d3c73795692de` |

Additional authority, disposition and routing identities checked:

| File | SHA-256 |
|---|---|
| W `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| W `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| W `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| W `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| W `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| W `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| W `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| W `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| W `UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| W `UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| S `delivery.py` | `9fabf26997cd7f210e503912d7bbbd4636c605406d61a4c16cf91c7c0492fb88` |
| S `daemon.py` | `f414921299eef9c45b2724203f9e10d776b51d1832b259a888845ffbd390172e` |

Hash agreement establishes identity, not conformance. Sol’s report describes an uncommitted development state; this review binds the committed candidate above, including Claude’s test-transport correction.

## 2. SERIOUS CHALLENGE

**SC-I13A-A01 remains open with the owner.** Exact registry creation can distinguish a tagged, unreadable existing identifier from an absent identifier through uniqueness refusal versus creation. I-120 retains that disclosure and the write-only-session limitation. These repairs do not change registry admission or resolve its policy conflict.

**No new SERIOUS CHALLENGE** to D1, D2 or D3 is established. The decision below is scoped to this repair delta and does not close or ratify the challenged admission behavior.

## 3. Disposition of fourth-review findings

### F-I13AR3-A01 — Repaired by inspection

The expansion hint now preserves the named task:

- S `overview.py:312–318` constructs the index call from the original revision and, when present, `task_ref`.
- The zero-content path receives that call through `delivery.read`.
- The non-fitting-value path receives it through `pack` and `NothingFits`.
- Assembly expiry uses the same identity and task binding at S `overview.py:389–391`.

The test at T `test_overview.py:421`, `test_R4_expand_budget_hint_executes_under_the_named_allowance`, discriminates the original failure. It exhausts the default allowance, funds the named allowance, follows the **actual returned call**, checks index delivery, checks the release’s task key, and verifies the named balance decreases. It exercises both non-fitting content and `max_content: 0`.

Without the task-binding repair, the retry selects the exhausted default allowance and cannot satisfy those assertions. `c13a_r4_drop_task_from_expand_hint` removes exactly that binding. Its actual intended-test kill remains an execution condition.

**Other delivery context:** For this targeted coordination route, the revision determines scope; principal and session come from the authenticated connection. The retry deliberately changes the detail to `index` and omits the restrictive `max_content`. It does not need a hub level, scope selector or continuation token. I found no additional required delivery-context field lost by this fallback.

### L-I13AR3-A02 — Retained and explicitly stated

I-119 now says that a value above the content bound cannot be read whole in 13a. The index hint supplies identity and qualifications, not value pagination. Escalation or a value continuation remains owed to a later increment.

This accurately scopes the behavior; it does not repair universal whole-value reachability.

### Earlier dispositions carried through the fourth review

| Finding | Current disposition |
|---|---|
| **F-I13AR2-A01 — counted relationships lose provenance** | Preserved for displayed and counted conflicts, including unknown conflicts. Duplicate overflow is now deliberately **uncounted**, so its former dependency obligation no longer applies. Displayed cues retain support. |
| **L-I13AR2-A02 — input-sized work outside checked loops** | Retained in I-118. Targeted pairing is narrower, but this is not a population-independent latency guarantee. |
| **F-I13AR-A01 — fallback strips qualifications** | Prior repair preserved; the generic duplicate notice also survives index projection and text rendering. |
| **F-I13AR-A02 — payload loss erases ownership conflict** | Prior repair preserved. Same-key ownership conflicts still use canonical key identity. |
| **F-I13AR-A03 — whole-line work** | Prior bounded checks preserved; timing and scaling qualifications remain. |

## 4. Simplification and regression assessment

### Claude R4-1 — Repaired by inspection

The repair removes the counted-overflow mechanism rather than extending it:

- S `coordination.py:677–695`: only the first eight duplicate cues add peer and registry support. Overflow adds the generic notice, with no count or additional dependencies.
- S `coordination.py:809–847`: targeted expansion collects relationships for its target, with unbounded dependency retention; the hub keeps bounded retention.
- S `overview.py:145–156, 425–427`: targeted lines bypass the hub’s 64-dependency omission rule.
- S `overview.py:583–590`: release items include every distinct record-backed source of the returned line, under deadline checks.

The tests provide distinct discriminators:

| Test | What it distinguishes |
|---|---|
| `test_R4_duplicate_overflow_has_no_count_or_dependencies` | No omitted-cue count; exactly the displayed peers and keys contribute support; overflow-only X classes and tags do not contaminate other lines. |
| `test_R4_shared_word_leaves_33_records_in_hub_and_expand` | All 33 records remain reachable through paged hub enumeration and individual expansion; displayed-cue support reaches the release ledger. |
| `test_R4_expand_keeps_every_dependency_above_the_hub_limit` | A target with 71 dependencies remains present, with all release items, class/tag unions and counted conflicts. |
| `test_R4_expired_targeted_expand_returns_only_a_budget_hint` | Expiry during conflict collection yields an accounted, content-free `budget_limited` response for both full and index requests. |

The 71-dependency test uses synthetic canonical rows and the production assembly and packing code. It is useful evidence for dependency preservation, not PostgreSQL performance or release-race qualification.

**Claude’s transport correction is appropriate.** The 33-record test now uses MCP for `expand`; S `daemon.py:880` restricts that operation to MCP. The hub calls remain direct CLI calls. The correction reaches the supported expansion route without weakening the assertions.

### Answers to the requested falsification questions

**Can an uncounted cue imply something about an unread record?** The returned overflow representation contains no peer identity, exact count, value, class or tag. Its text is only “More possible duplicates may exist.” Eligibility checks precede relationship construction. Within the expressly permitted meaning of that notice, I found no assertion requiring provenance from an omitted cue. The notice must not be interpreted as an exact population statement.

**Can a displayed cue or conflict lack provenance?** I found no such path in the changed mechanism. Displayed cues retain peer and registry revisions. Displayed and counted conflicts retain their support. Public class/tag unions and release membership use the complete retained source sequence, even though visible source identities remain capped.

**Can a readable coordination record be unreachable through `expand`?** The dependency-cap counterexample is repaired. Universal successful retrieval is still not established: content limits, insufficient allowance, dependency eligibility and repeated assembly expiry can prevent delivery. An index retry also performs assembly, so repeated expiry is not a progress guarantee. These are scope limits, not a surviving instance of the repaired silent target omission.

### Regression conclusion

I found **no new blocking regression** in the inspected delta.

The target-only relationship path preserves same-kind, same-key, ownership and unknown-value rules. Closed targets still receive their ordinary projection without being treated as open peers. Unsuccessful-action conflict attribution remains attached to the target. Hub omission accounting and Change-line dependency limits remain in place.

The six new mutants address the changed mechanisms. Retiring the old counted-duplicate-support mutant is justified because its required behavior was intentionally removed; separate mutants now test overflow counting, overflow dependencies and displayed-cue support.

## 5. New findings and retained limits

**No new material defect requiring a repair was established.**

The following limits remain material to interpreting a PASS:

| Limit | Location and concrete boundary | Disposition |
|---|---|---|
| **Hub dependency threshold** | S `overview.py:152`; I-118. Sixty-four mutually conflicting open ownership claims on one key give each line 65 dependencies: the 64 records plus the registry revision. Those hub lines are omitted and counted. | Explicitly stated. Targeted expansion bypasses this cap. No universal hub-completeness claim. |
| **Whole-value reachability** | S `overview.py:558–580`; I-119. The existing 70,000-character fixture cannot fit the page ceiling; its index retry returns no value. | L-I13AR3-A02 / Claude R4-2 retained. Later escalation or value continuation is owed. |
| **Hint retention** | S `delivery.py:176–191`; I-77 and I-119. An oversized envelope drops the entire hint and records `next_calls_omitted`. Sol reports a 128-character CJK task reference demonstrating this with the stand-in tokenizer. | Disclosed limit, not a stripped-task retry. I inspected the dropping mechanism but did not reproduce the example or qualify it with the pinned tokenizer. |
| **Timing** | S `overview.py:298, 389–391`; I-118. A population that repeatedly exhausts assembly can repeatedly return `budget_limited`, including at index. | No pilot-scale latency or eventual-progress qualification. |

## 6. Disposition of revised readings

| Reading | Disposition |
|---|---|
| **I-115** | Supported as a current description. The inactive-but-formerly-cited interpretation question is explicitly assigned to 13b; this review does not decide it. |
| **I-118** | Supported within its stated limits. It correctly separates uncounted cue overflow from counted conflicts, states the hub threshold, and retains scaling and timing qualifications. |
| **I-119** | Supported with the stated content, deadline and envelope limits. Named-task preservation is repaired. “Never omits its target” means no dependency-cap omission, not guaranteed successful delivery under every budget or eligibility state. |
| **I-117** | Provenance and release-accounting disposition preserved for the inspected paths. |
| **I-120** | Accurately carries SC-I13A-A01; no policy closure. |
| **I-121 and unchanged readings** | No new qualification supplied by this delta. Prior integration and deferred-increment obligations remain. |

These dispositions assess the implementation readings; they do not ratify new upstream authority.

## 7. Decision and evidence conditions

**PASS for increment 13a within the stated scope of this delta review, conditional on the required runs.**

I checked the committed repair delta, the prior counterexamples, displayed and counted relationship provenance, targeted dependency retention, expiry behavior, named-task retry accounting, relevant transport routing, test discriminators, mutant definitions and revised readings. F-I13AR3-A01 and Claude R4-1 are repaired by inspection. No new concrete blocking counterexample survived that inspection.

The PASS remains conditional on:

1. The full suite and required Unix run passing on the final candidate.
2. Every required mutant being killed by its intended test for the intended reason.
3. Preservation of inherited integration conditions, including pinned-tokenizer checks where applicable.

The reported 147-test run, isolated corrected-test pass, offline results and 510-definition anchor preflight are **author/integrator reports**. I reviewed their summaries and associated test code, not raw execution traces, and did not reproduce them. The isolated test pass does not establish that the final assembled suite passed.

This review grants no implementation acceptance, deployment authority, additional gate passage or closure of SC-I13A-A01.

## 8. Closing disclosures

**Material findings.** No new material defect. The two local blockers are repaired by inspection. The open registry-membership challenge and the limits above remain.

**Realized results and null envelope.** I produced hash-verification and static review evidence and reviewed reported development results. I ran no tests, mutants, benchmarks or application workloads.

Examined: parent/candidate differences, applicable authority clauses, dependency collection, source/class/tag projection, release membership, downstream class inheritance, budget fallback, transport routing, tests and revised readings.

Materially unexamined: actual PostgreSQL and Unix execution, raw result logs, intended mutant kills, pinned-tokenizer envelope behavior, live races, pilot-scale time and memory, and deferred lifecycle/retrieval integration. Materiality was assessed against provenance preservation, truthful qualifications, task accounting and bounded retrieval behavior.

**Variants.** I compared two production code states, parent and candidate, and inspected six new fault-injection definitions, three changed inherited definitions and one retired definition. I executed no variants and selected no implementation or scientific result. No held-out data was used. Sol reports one repaired production state and ten distinct offline mutant variants, including a rerun after changing an assertion; the request additionally reports Claude’s transport correction. I did not reconstruct the complete earlier selection history or treat those upstream runs as my executions.

**Recorded tensions against D1/D2.** I searched local authority and review material, closure ledgers, ratifications and `history/SEMANTIC_EVOLUTION.md`, using current owner identities and relevant predecessor findings: F-2, F-3b, R64-03, S62-1, SC-TE05, SC-D2110-01, F625-01 and F-D122-01. I inspected the relevant current canonical clauses and ratification bindings.

| Record and asserter | Recorded disposition and binding |
|---|---|
| Astra’s Core 6.25 closure ledger: **R64-03, S62-1** | Records **closed**, against D1 1.20/core 6.25. Current D1 1.22 retains F-3b. |
| Same ledger: **SC-TE05** | Records exact decision/signature binding **closed**. Astra’s R19/R20 record separately records retaining reported/recorded distinctions as **owner-decided**. |
| Same ledger: **SC-D2110-01** | Records token-unit separation **closed** against D2 1.11. |
| Same ledger and owner ratification recorded by Claude: **F625-01** | **Owner-decided editorial debt**, D-135. The defining equation governs; the unit-cell omission remains. |
| D1 1.22 owner ratification recorded by Claude: **F-D122-01** | Historical-predecessor wording debt carried to the next revision. |

These are attributed recorded dispositions, not new closures by this review. I found no additional D1/D2 tension changing this delta’s judgment within that bounded search. Native issues, unpublished owner discussions and exhaustive predecessor-review coverage were not reached.

This final message is the authorized review record. Repository persistence remains with the coordinator.

