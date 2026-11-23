# UPMS Slice 1a-core Increment 13a Third Repairs Review (Astra)

**Reviewer:** Astra, GPT-6, OpenAI family, through the Codex harness.  
**Date:** 23 November 2026.  
**Status:** Additional, same-family review. Sol and I share the OpenAI family; this is not independent-family corroboration. Common-mode and prior-review anchoring risks remain.  
**Governing protocol:** SSDP 7.2.1.

**Candidate:** `b130c752478a69c4e4bd615744d5b4e7b2ae5942`  
**Parent:** `231401bf6acf8b9a9a758499d8894219a61ea759`  
**Worktree / branch:** `.dev/wt13` / `upms-increment-13a`

**Decision: NO-PASS within increment 13a’s stated scope**, on F-I13AR3-A01 below. The previous dependency-accounting blocker is repaired by inspection. The new expansion fallback loses the named task’s budget context, so its advertised next call can fail despite sufficient allowance for that task.

I wrote, created, renamed and deleted no files, ran no tests or implementation programs, performed no database operations, and launched no agents. The worktree was clean at final inspection.

## 1. Files and hashes checked

All **20 supplied hashes matched**.

Exact repository-relative prefixes:

- **W:** `workplans/active/`
- **S:** `.dev/wt13/src/upms/`
- **T:** `.dev/wt13/tests/`

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| W `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| W `UPMS_Review_Request_Slice_1a_Core_Increment_13a_Second_Repairs.md` | `952b67a28d5eb1818cdbc1d625dd352cf1a9c85a93f399b65cad81d2b4972774` |
| W `UPMS_Slice_1a_Core_Increment_13a_Second_Repairs_Claude_Review.md` | `52f9d4de3b20c1bc6194d670f670e58b176ad236934c1b79b36caeb2770842ae` |
| W `UPMS_Slice_1a_Core_Increment_13a_Second_Repairs_Astra_Review.md` | `cd88b79b5f76eb6069326e915866644533a82634693e9b31f5ec03927ea7556b` |
| `.dev/runs/s13ar3/brief.md` | `5bb4fbc56764643b6a7ece68ac1c496d371582bda680e96ea0b657932642006e` |
| `.dev/runs/s13ar3/report.md` | `00d828618335f38f326642e1931e395bd4ae694e0341481f835cd292ac4cf17e` |
| `.dev/runs/s13ar3b/brief.md` | `71acf1485512898c4eb26d0befe26927d40ba479711c507b47c012a964975bd3` |
| `.dev/runs/s13ar3b/report.md` | `5e6e4be696e22ad06d46d1d30a08973305b9647c93920ba41a2a413cd3d72044` |
| S `README.md` | `8efe0bb87210e3f9f7dbd548d8dc53de94373220e037b954717658a3fdafe14a` |
| S `coordination.py` | `059b391d6db145c97b7204a464b55045fd2896f8c76f851976e90b34d9f1c6fa` |
| S `delivery.py` | `9fabf26997cd7f210e503912d7bbbd4636c605406d61a4c16cf91c7c0492fb88` |
| S `overview.py` | `8f04888974e0483ae19e3a95b04e3bf5f6acf6f5333c89ad6da6c93a988c647b` |
| T `README.md` | `c9bd2d5d65a891e3dee1cefe7dbc8419ccab0df7e97c6ab88897de2decd886cd` |
| T `review_mutants.py` | `a301351131d6b7947d3db8bb43b1200f45bab2776457161520a1e79c52e41f5a` |
| T `test_coordination.py` | `5aa634a22944c26461e8760a3958df0a317b6152eb5cb50333e5e050ca4fc070` |
| T `test_overview.py` | `8db022688a600a42e40e8798e22d06220b3e7f0ab901b8af28b7d9eab91350b8` |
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
| W `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| W `UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| S `daemon.py` | `f414921299eef9c45b2724203f9e10d776b51d1832b259a888845ffbd390172e` |

Hash agreement establishes identity, not conformance. Sol’s reports describe pre-commit working states; this review binds the committed candidate above.

## 2. SERIOUS CHALLENGE

**SC-I13A-A01 remains open with the owner.** An exact `new` can distinguish a tagged, unreadable existing registry identifier from an absent identifier through uniqueness refusal versus creation. This delta leaves admission behavior unchanged. I-120 records the challenge and the write-only-session limitation without resolving the policy conflict.

No new SERIOUS CHALLENGE to D1, D2 or D3 is raised. F-I13AR3-A01 is a D4 implementation defect.

## 3. Disposition of prior findings

“Repaired by inspection” does not establish execution or intended mutant kills.

| Finding | Disposition |
|---|---|
| **F-I13AR2-A01 — counted relationships lose provenance** | **Repaired by inspection.** `Relationships.conflict` and `duplicate` retain dependencies before applying display caps. `Line.public` unions classes and tags over all retained dependencies; `pack` releases those revisions. More than 64 distinct dependencies cause whole-line omission. |
| **L-I13AR2-A02 — input-sized operations outside checked loops** | **Accurately stated in I-118.** Pair-iterator pooling and checkpoint deduplication remain population/input-sized operations. No population-independent work-interval guarantee or pilot timing qualification is established. |
| **F-I13AR-A01 — fallback strips qualifications** | Prior repair preserved. The fallback retains ordinary index qualifications or omits and counts the line. It now also handles dependency-overflow sentinels. |
| **F-I13AR-A02 — payload loss erases ownership conflict** | Prior repair preserved. Canonical key identity still supports ownership conflicts; missing values still produce explicit unknown relationships. |
| **F-I13AR-A03 — whole-line work** | Prior bounded repairs preserved, with L-I13AR2-A02 retained. This review does not promote the checks and caps into a universal latency guarantee. |
| **Claude R3-1 — targeted value truncation** | The 240-byte truncation and missing `full` layer are repaired. The replacement next-call behavior has F-I13AR3-A01 below. |
| **Claude R3-2 — interpretation label lost with payload** | Repaired by inspection. A readable canonical rendering basis supports the label and is included in release items. |
| **Claude R3-3 — Change dependency truncation** | Repaired by inspection. A Change line includes all dependencies through 64, or is omitted and counted as a unit. |

The discriminating evidence is materially stronger:

- `test_R3_ninth_claim_supports_expansion_and_inherits_into_a_note` follows the omitted ninth peer through the line’s class/tag unions, release ledger and subsequent note’s X inheritance.
- `test_R3_counted_relationships_keep_the_ninth_peers_sources` covers conflicts, unknown conflicts and duplicate cues.
- The overbound coordination and Change tests exercise whole-line omission and the 64/65-reference boundary.
- The hub/expand test distinguishes the capped hub value from the exact targeted value and checks `full`.
- The retired-unit-key test checks both the interpretation label and its supporting release item.

Their corresponding mutants target the repaired mechanisms. I inspected the definitions and assertions; I did not execute them.

The `s13ar3b` assertion correction is justified: `sources[0].revision_id` identifies the requested coordination record, while `handle` identifies the projected line. Expecting a top-level `revision_id` in the compact index projection was inconsistent with `Line.public("index", ...)`.

## 4. New finding and qualification limit

### F-I13AR3-A01 — Medium, blocking: expansion’s budget hint drops the named task

**Owner:** D4 implementation.

**Locations:**

- S `overview.py:304, 312–314`: reads `task_ref`, then constructs the replacement call using only `revision` and `detail`.
- S `overview.py:570–576`: uses that call when the requested value does not fit.
- S `delivery.py:159–167`: absent `task_ref` selects the default allowance, not the original named task.
- S `delivery.py:228–237`: the zero-content path returns the same hint; an exhausted allowance instead returns escalation.
- T `test_overview.py:379–391`: tests only the default-task case.

**Contracts:** D4 §§10.5 and 10.10: next calls obtain omitted material under the response/task budgeting rules. The repair request expressly requires a usable next call.

**Concrete counterexample, derived from the code:**

1. A session’s default task allowance is exhausted. Named task `T` still has sufficient allowance for a compact index response.
2. The caller requests:
   ```json
   {
     "revision": "R",
     "detail": "full",
     "task_ref": "T",
     "max_content": 0
   }
   ```
   Here `R` is an ordinary readable coordination revision.
3. The original call correctly evaluates `T`’s allowance, then returns `budget_limited` because `max_content` is zero.
4. Its advertised next call is:
   ```json
   {
     "tool": "upms_expand",
     "args": {
       "revision": "R",
       "detail": "index"
     }
   }
   ```
5. Executing that call selects the exhausted **default** allowance. It returns another envelope without the index content and asks for escalation.
6. The same index request with `task_ref: "T"` can return the locator without escalation.

No concurrent spending, authorization change, oversized index or upstream ambiguity is needed. The failure comes from losing an already supplied delivery-context field. If the default allowance has funds instead, following the hint charges a different task.

**Why the tests miss it:** The integration test omits `task_ref` throughout and reconstructs a default-task index call. Its mutant tests hint presence and revision identity, not preservation of the allowance selected by the original request.

**Bounded repair:** Preserve the effective named-task budget context in the actionable fallback. Cover both the `max_content: 0` path and the non-fitting-value path. Execute the returned call with default and named-task allowances deliberately different, and assert successful index delivery and charging to the intended task. Add a mutant that drops that binding. Preserve the envelope’s confidentiality and size constraints.

This is a local repair; it does not require changing D1–D3.

### L-I13AR3-A02 — Nonblocking scope limit: an index hint does not make every whole value reachable

**Locations:** S `overview.py:313–314, 554–576`; S `delivery.py:49`; S `daemon.py:640–658`.

**Concrete trajectory:** The existing test’s `"distinct word " * 5000` value has 70,000 characters. It exceeds `PAGE_CHARS`, so targeted `full` and `excerpt` cannot return it through this packer. The suggested `index` call returns identity and qualifications, without the value. It supplies no continuation through the value.

Thus the answer to “Is the whole value **always** reachable at `full` or through `next_calls`?” is **no**. What this repair establishes is narrower: fitting values are returned whole; non-fitting values are explicitly budget-limited and offered a locator fallback, subject to F-I13AR3-A01.

I treat this as a stated limit under D-147 because the repair brief and Claude’s R3-1 explicitly allowed a budget-limited smaller-layer response. It is not a second blocking finding in this delta.

**Bounded follow-up:** Keep that limitation explicit. A universal whole-value reachability claim would require an actual value-pagination or other retrieval path, with tests that reconstruct the complete value.

## 5. Dependency, omission and regression assessment

Within the inspected paths, I found no remaining instance of a **counted relationship on a retained line** losing its supporting revisions, class union, tag union or release items.

The distinction between two caps is now coherent:

- Display caps omit individual entries while retaining their semantic dependencies.
- The dependency cap omits the entire line and increments whole-line omission accounting.

`pack` selects public lines and release sources from the same filtered sequence. Its total includes dependency-omitted lines; its ordinary remaining count covers pageable lines. The deadline fallback counts omitted enumerated lines and preserves unknown total population when enumeration is incomplete.

The interpretation-label change also avoids conflating interpretation support with withdrawal support: finding a rendering basis no longer incidentally triggers the withdrawn-record label.

Sol’s cross-scope-basis observation is a future applicability limit, not an additional blocker established here: D4 §5.2 specifies one personal scope per user in this single-user slice. The release right’s scope check remains present.

I inspected the complete eight-file delta, including the nine added mutant definitions and two adjusted inherited anchors. No additional material regression was established beyond F-I13AR3-A01.

## 6. Disposition of revised readings

| Reading | Disposition |
|---|---|
| **I-115** | Supported by inspection: canonical rendering kinds preserve the interpretation label after decision-payload loss, with the supporting revision released. Existing eligibility and deferred retraction boundaries remain. |
| **I-117** | The prior counted-relationship provenance objection is repaired for retained lines. |
| **I-118** | Supported within its stated limits: complete dependencies or whole-line omission, hub-only value excerpts, explicit omission counts, and retained timing qualifications. |
| **I-119** | `full` negotiation, whole fitting values and compact-index identity are supported. Its budget fallback requires F-I13AR3-A01’s task-context repair. It does not establish universal whole-value reachability. |
| **I-120** | Accurately records the unresolved registry-membership challenge; no policy closure. |
| **I-121 and unchanged readings** | Prior bounded dispositions remain. This delta supplies no new pinned-tokenizer, client-compatibility or deferred-increment qualification. |

## 7. Evidence and decision

**NO-PASS for increment 13a within its stated scope**, on **F-I13AR3-A01**.

The earlier provenance counterexample is repaired. The remaining concrete counterexample is the named-task expansion fallback switching to an exhausted default allowance. Passing the existing tests and mutants would not discriminate that failure.

The reported **142 tests, OK, 3 skipped**, **26 offline passes**, **505 mutant definitions with zero invalid anchors**, and reported offline mutant kills remain author/integrator reports. I reviewed the summaries, not raw execution traces, and did not reproduce those results.

After repair, any PASS remains conditional on the full suite, Unix run, inherited integration conditions, and every required mutant being killed by its intended test for the intended reason. This review grants no implementation acceptance, qualification, deployment authority or gate passage.

## 8. Closing disclosures

**Material findings.** One new blocking D4 finding, F-I13AR3-A01; one explicit reachability limit, L-I13AR3-A02. SC-I13A-A01 remains open. No empirical scientific discovery is claimed.

**Realized results and null envelope.** I produced hash-verification and static review evidence and reviewed reported development results. I ran no tests, mutants, benchmarks or database workloads.

Examined: the committed repair delta, dependency aggregation, line omission, source/class/tag projection, release membership and downstream class inheritance, targeted expansion, task-budget selection, interpretation labels, tests, mutants, revised readings and relevant accepted authority.

Materially unexamined: actual PostgreSQL and Unix behavior, raw test logs, intended mutant kills, pinned-tokenizer envelope fitting, live release races, pilot-scale latency/memory, and deferred lifecycle/retrieval integration. Materiality was judged against provenance preservation, truthful qualification, task accounting and usable bounded-response behavior.

**Variants.** I compared two code states, parent and candidate, and inspected nine new fault-injection definitions plus the changed inherited anchors. I executed no variants and selected no implementation or scientific result. No held-out dataset was used. Sol reports two implementation snapshots and six offline mutants, subsequently rerun; those are upstream reported history, not executions by me. Earlier selection history was not reconstructed.

**Recorded tensions against D1/D2.** I searched local `workplans/active` and `history`, using the current owner identities and relevant anchors, including F-2, F-3b, R64-03, S62-1, SC-TE05, SC-D2110-01, F625-01 and F-D122-01. I inspected the applicable current ratifications, the relevant canonical clauses, and the two named Astra closure records. This was a bounded search, not exhaustive adjudication of all historical matches.

The recorded entries are:

| Record | Recorded status and binding |
|---|---|
| **R64-03, S62-1** | The Astra-authored Core 6.25 ledger records them **closed**, against D1 1.20/core 6.25. Current D1 1.22 retains F-3b. |
| **SC-TE05** | That ledger records exact decision/signature binding **closed**. The Astra R19/R20 closure record separately records retention of reported/recorded distinctions as **owner-decided**. |
| **SC-D2110-01** | The Astra ledger records token-unit separation **closed** against D2 1.11. |
| **F625-01** | The ledger records **owner-decided editorial debt**, following D-135. The owner ratification, recorded by Claude, retains the defining equation while carrying the unit-cell defect. |
| **F-D122-01** | D1 1.22’s owner ratification, recorded by Claude, carries the historical-predecessor wording debt forward. |

These are the records’ attributed dispositions, not new closures by this review. I found no additional D1/D2 tension changing this delta’s judgment. Native issues, unpublished owner discussions and exhaustive historical coverage were not reached. The new blocker concerns D4 delivery-context preservation, not the validity of the scientific or numerical parents.

This final message is the authorized review record. Repository persistence remains with the coordinator.

