# UPMS Slice 1a-core Increment 13a Second Repairs Review (Astra)

**Reviewer:** Astra, GPT-6, OpenAI family, through the Codex harness.  
**Date:** 23 November 2026.  
**Review status:** Additional, same-family review: Sol and I share the OpenAI family. This supplies no outside-family independence and retains common-mode and prior-review anchoring risks.  
**Governing protocol:** SSDP 7.2.1, as specified by the approved workplan.

**Candidate:** `231401bf6acf8b9a9a758499d8894219a61ea759`  
**Baseline and parent:** `f7099b080d9de91eca42a4d31e1e774b31bb046d`  
**Worktree / branch:** `.dev/wt13` / `upms-increment-13a`

**Decision: NO-PASS within increment 13a’s stated scope.** The original fallback and unavailable-payload counterexamples are repaired by inspection. The relationship cap introduces a source-accounting defect: an omitted relationship still contributes a displayed count, but its supporting revisions and source classes disappear.

I created, modified, renamed and deleted no files, ran no tests or implementation programs, performed no database operations, and launched no agents. The worktree was clean at final inspection.

## 1. Files and hashes checked

All **20 supplied hashes matched**, initially and at completion.

Prefixes below are exact repository-relative paths:

- **W:** `workplans/active/`
- **S:** `.dev/wt13/src/upms/`
- **T:** `.dev/wt13/tests/`

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| W `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| W `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| W `UPMS_Review_Request_Slice_1a_Core_Increment_13a_Repairs.md` | `4c7cf70e44a9c49278d4fd34d01c8e21c6d3d97abfe9573f90e0e9109d76431a` |
| W `UPMS_Slice_1a_Core_Increment_13a_Repairs_Claude_Review.md` | `b2443db7ddce096d1a3670bbb2997a8b0f94587c13d43a669d4a813a147d5fa1` |
| W `UPMS_Slice_1a_Core_Increment_13a_Repairs_Astra_Review.md` | `a139b560e55c38ef2f25bfec941567ae1ae50e24a90988d731b0c6eb0c336256` |
| `.dev/runs/s13ar2/brief.md` | `32868e580921847c224a012c9dd69a1b1c1552cb134e559671b60ea1a3753d44` |
| `.dev/runs/s13ar2/report.md` | `b3e367c950978a448d34923b2684589c1af09ebbb3469001e2c81e14468dd192` |
| S `README.md` | `e1b4090e0d51ef3d4a49c21bf109c1de806fe52fd05784b165c9b41b2d4c9208` |
| S `coordination.py` | `5e91196b5d681763fa84370e2b8f8699ab30b63146b2e228467704d39a65ead1` |
| S `mcp.py` | `207ea65feed436266b5c0f58274630b1ba34124cbe84778ce7e336e2e6db54ee` |
| S `overview.py` | `0519c7fb71a305717fc4e095b183a8f7282d4cfd80dd46163d4bcf02ccc88f86` |
| S `reads.py` | `2b5a88b789abf1de65f4ff4f1f131baa302ca3c9c5aafa467f5a4f736b1122ce` |
| T `README.md` | `bfaa4b5a4b90bf9148bec62b4079ee35b906d203baa14a5db14de05369c12c12` |
| T `review_mutants.py` | `f3a4af455fe0147a04c3251136d43d83061341d274738715cc21547ee86691cb` |
| T `test_coordination.py` | `b03ae5ce64faa09594233e382575191c4370a2370c18f756ce628e4a863f5bb5` |
| T `test_overview.py` | `f74b8fc0f2b0414a14328a1c8c4340a96c1f7a87aeb640976877c3ada636246a` |
| S `daemon.py` | `f414921299eef9c45b2724203f9e10d776b51d1832b259a888845ffbd390172e` |
| S `checkpoint.py` | `a616a4dfb55a800e1a10a7d014f25d1b3c1d486f9c56513b95565bdbc33572bc` |
| S `refsize.py` | `6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05` |

Additional authority, disposition and supporting-code identities checked:

| File | SHA-256 |
|---|---|
| W `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| W `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| W `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| W `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| W `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| W `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| W `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| W `UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| W `UPMS_Owner_Decisions_Gate0_2026-11-06.md` | `47b107fa8ed7f70b6310a504dde4081aaae26e52367188175dff4c72a95efac4` |
| W `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| W `UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| S `capture.py` | `a9b19ae85fd7ab6d993fc2d70aba796e6b0e9541c850d0c35b8d3c73795692de` |
| S `release.py` | `2eebf734c6b04a595aa4c5eeeb0b340a091f5d83df8a93111cb66b6e8e6f5947` |
| S `delivery.py` | `d09cbd05d8dfefd660d86dc8c3d575c76a98eb3a02082fd26b925791c0962d6e` |

Hash agreement establishes identity, not conformance. Sol’s report describes the pre-commit working state at `f7099b0`; Git and the supplied hashes bind this review to `231401b`.

## 2. SERIOUS CHALLENGE

**SC-I13A-A01 remains open with the owner.**

The tagged-registry membership counterexample remains: an exact `new` request distinguishes an unreadable existing identifier from an absent identifier through uniqueness refusal versus creation. This round deliberately preserves admission behavior.

I-120 now correctly states that a write-only session cannot record coordination in this slice because it cannot obtain the required read-authorized offer. That clarification does not resolve the challenge for callers who can obtain offers while particular tagged keys remain unreadable.

No new SERIOUS CHALLENGE to D1, D2 or D3 is raised. The blocking finding below is a D4 implementation defect under the existing source-projection contract.

## 3. Disposition of the second-review findings

“Repaired by inspection” is conditional on the required executions and intended mutant kills.

| Finding | Disposition |
|---|---|
| **F-I13AR-A01 — fallback strips qualifications** | **Repaired by inspection.** `partial_page` retains the line and uses the ordinary compact index projection. Decision status and labels, attributed conflicts, claimed fulfilment and relationship omission counts survive. Lines rejected by the fallback’s bounds contribute to `omitted = enumerated − returned`. |
| **F-I13AR-A02 — unavailable payload erases ownership conflict** | **Repaired by inspection.** `ProjectedRecord` preserves canonical key identity independently of either decrypted payload. Ownership conflicts use that identity; value-dependent pairs with a missing value carry `unknown: payload unavailable`. |
| **F-I13AR-A03 — whole-line aggregation and tokenization** | **The cited aggregation, fingerprint and tokenizer counterexamples are repaired by inspection.** Relationship lists are bounded, values are excerpted, fingerprint updates are chunked, and each page part is bounded before tokenization. Retries share one deadline. This does not establish that every uninterrupted operation is independent of population; see L-I13AR2-A02. The cap also introduces F-I13AR2-A01 below. |

The new tests discriminate the original defects:

- `test_R2_expires_after_assembling_a_labelled_decision_and_conflicts` exercises expiry after real assembly.
- `test_R2_fallback_keeps_qualifications_or_counts_omission` checks retained labels, conflicts, claimed fulfilment and an omitted line.
- `test_R2_unavailable_same_key_conflicts_in_hub_and_explicit_expand` checks both endpoints, both read surfaces, and value-dependent unknowns.
- The large-population, fingerprint, excerpt and shared-deadline tests target their corresponding repairs. Their mutants restore the relevant defective mechanisms.

I inspected these tests and definitions; I did not execute them.

The prior authorization-before-routing, explicit archive access, compact index and UTC-display dispositions remain unchanged. The daemon’s coordination routing and the explicit-read authorization checks remain present.

## 4. New findings and limits

### F-I13AR2-A01 — Medium, blocking: relationship caps discard provenance for displayed omission counts

**Owner:** D4 implementation.

**Locations:**

- S `coordination.py:657–685`: overflow increments counters but discards the supplied supporting revisions.
- S `overview.py:65–78`: source classes and tags come exclusively from retained `Line.sources`.
- S `overview.py:554–562`: release items likewise come exclusively from retained sources.
- S `capture.py:402–417`: subsequent session-write classes derive from the revisions recorded as released.

**Contracts:** D4 §§11.2 and 13.1; core §10.5.5. A derived line must retain its sources’ classes and the supporting release accounting. A display cap does not make a source cease contributing to a displayed derived fact.

**Concrete counterexample:**

1. Create ten readable, open ownership claims on one registry key.
2. Arrange their commit order so that, for the newest claim `A`, the first eight peers are R-class and the ninth, oldest peer `B`, additionally carries X. The key and other retained sources do not carry X. Such a `B` can be authored by a session previously exposed to X-class material.
3. A fresh reader explicitly expands `A`, avoiding unrelated hub lines and prior exposure to `B`.
4. `Relationships.conflict` retains eight peers. For `B`, it increments `conflicts_omitted` and discards `(B, key_revision)`.
5. The response states `conflicts_omitted: 1`. That is a computed fact about `B`, but the line’s `source_classes` omits X and its release items omit `B`.
6. A subsequent note from this reader consequently does not inherit X through this release.

The omitted relationship is counted; its provenance is not preserved. The same loss applies to overflow duplicate cues and unknown-conflict counts.

This is not a claim that a hidden record is initially counted: eligibility precedes relationship construction. Nor is it a demonstrated release race. It is a static mismatch between the displayed derived fact and its recorded inputs.

**Why the new test misses it:** The 180-record fixture supplies identical A-class sources. It checks counts, displayed-source bounds and a retained conflict’s release membership. It does not place a distinct source class on an overflow relationship or inspect that relationship’s contribution to release accounting.

**Bounded repair:** Separate display truncation from semantic dependency retention. Keep supporting revisions and class/tag unions for counted relationships within the internal dependency bound, even when their individual entries are not displayed. If the complete dependency set exceeds that bound, omit the affected line with explicit accounting rather than release a partially sourced qualification. Do not silently truncate semantic dependencies at 64.

**Discriminating evidence:** Use the ten-claim trajectory above. Require either:

- the counted peer’s class and supporting revision to survive into the line and release accounting; or
- omission of the affected line with an explicit omission count.

Also test the internal dependency-bound overflow and duplicate/unknown variants.

### L-I13AR2-A02 — Low, nonblocking qualification limit: bounded output work is not a universal bounded-operation guarantee

**Locations:** S `coordination.py:802`, constructing `combinations(open_rows, 2)`; S `checkpoint.py`, the final `list(dict.fromkeys(sources))` in `project`.

**Concrete trajectory:** With a growing open-record population, constructing the combinations iterator materializes its input pool before the first checked pair. Likewise, checkpoint source deduplication completes before the overview applies its 64-source projection limit.

These are population- or input-sized operations outside the newly checked chunk loops. They prevent an unrestricted claim that *no* uninterrupted operation grows with the population.

**Disposition:** Treat this as a stated limit under D-147, not a measured 200 ms violation or an independent reason for NO-PASS. The specific oversized serialization and tokenization defects identified last round have been addressed.

**Bounded follow-up:** Keep I-118’s claim limited to the checks and caps actually implemented. If a population-independent work-interval guarantee is required, use checked indexed pair enumeration and checked source deduplication. Pilot-size timing and useful progress remain unqualified.

## 5. Fallback, caps and regression assessment

The fallback now preserves the mandatory qualifications already computed for retained lines. Its ordinary exclusion and fitting paths count omitted **assembled lines**. When enumeration is incomplete, total population remains unknown; the response does not manufacture a total. I found no additional fallback-stripping counterexample.

The relationship caps count excess conflicts, duplicate cues and unknown conflicts. Public-source truncation preserves the retained internal sources for release accounting. **F-I13AR2-A01 occurs earlier**, when overflow relationship dependencies are discarded.

Other inspected changes are coherent within their bounded scope:

- Canonical key identity survives unavailable coordination or registry payloads.
- Relationship comparisons use original values, not equal-looking truncated excerpts.
- The withdrawal label uses one readable witness for its existential claim.
- `reads.fit_page` treats an over-limit materialization as non-fitting before invoking the tokenizer.
- The MCP schema removes the top-level combinator and retains write-declaration guidance and daemon enforcement.
- Shared-deadline reassembly does not renew the assembly budget.

No additional material regression was identified in the inspected delta.

## 6. Disposition of revised readings

| Reading | Disposition |
|---|---|
| **I-115** | Supported for the repaired fallback: readable, computed decision labels now survive. Existing confidentiality and 13b retraction boundaries remain. |
| **I-117** | **Not fully supported:** its source/class preservation statement fails for counted overflow relationships under F-I13AR2-A01. |
| **I-118** | Exact display caps, excerpt limits, shared deadline and fallback accounting are supported. “Supporting revisions of displayed qualifications” must include dependencies of displayed omission counts. Retain the timing qualification limit in L-I13AR2-A02. |
| **I-119** | Compact-index and routing descriptions remain supported. Deferred increment-11 obligations remain deferred. |
| **I-120 / O-4** | Supported as an accurate description of the open challenge and write-only-session limitation; not a policy resolution. |
| **I-121 / N-1** | Schema structure and guidance are supported by inspection. The 1,970-token result is reported stand-in evidence; pinned-tokenizer and actual front-end compatibility remain unverified here. |
| **N-2 / N-3** | Their specific retry, excerpt and missing-payload mechanisms are repaired by inspection, subject to the new provenance finding and stated timing limit. |
| **Other unchanged readings** | Prior bounded dispositions stand; this delta review does not reopen or qualify deferred increments. |

## 7. Evidence and decision

I checked the complete nine-file repair diff, the affected projection and delivery paths, the new tests and mutant definitions, the revised readings, and the relevant accepted contracts and ratifications.

The reported **135 tests, OK, 3 skipped**, **23 offline tests**, **496 mutant definitions / zero invalid anchors**, and **90 `c13a_` definitions** remain author/integrator reports. I did not inspect raw execution traces, reproduce the counts, or establish intended kills.

**NO-PASS for increment 13a within its stated scope**, on **F-I13AR2-A01**. Passing the outstanding suite and mutants alone would not repair that source-accounting counterexample.

Following repair, a PASS remains conditional on the full suite, Unix run, inherited integration conditions, and every required mutant being killed by its intended test for the intended reason. This review grants no implementation acceptance, qualification, deployment authority or gate passage.

## 8. Closing disclosures

**Material findings.** One new blocking implementation finding, F-I13AR2-A01; one nonblocking qualification limit, L-I13AR2-A02. SC-I13A-A01 remains open. No empirical scientific discovery is claimed.

**Realized results and null envelope.** I produced hash-verification and documentary review evidence and reviewed development-result summaries as reports. I ran no tests, mutants, benchmarks or database workloads.

Examined: the repair delta, fallback qualification preservation, missing-payload relationships, caps, source/release accounting, schema changes, tests, mutants, readings and relevant authority.

Materially unexamined: actual PostgreSQL and Unix execution, pinned-tokenizer behavior, client schema acceptance, pilot-scale latency and memory use, full-suite regressions, live release races, and deferred lifecycle/retrieval work. Materiality was judged against truthful qualification, provenance, authorization and bounded-response contracts.

**Variants.** I compared two code states—the baseline and candidate—and inspected the ten new fault-injection definitions as documentary counterfactuals. I executed no variants and selected no implementation or scientific result. There was no held-out dataset. Sol’s reported 20 executed fault variants are upstream reported history, not additional executions by me; earlier selection history was not reconstructed.

**Recorded tensions against D1/D2.** I searched local `workplans/active` and `history` using the relevant owner names, revisions and anchors, including F-3b, R64-03, S62-1, F625-01 and SC-D2110-01; inspected the current ratifications and the two named Astra closure records; and checked the relied-on D1 withdrawal rule and D2 token-unit definitions.

The recorded entries include:

- **R64-03 and S62-1:** the Astra-authored Core 6.25 ledger records them **closed**, against D1 1.20/core 6.25. Current D1 1.22 retains F-3b. These are recorded dispositions, not new closure by this review.
- **SC-D2110-01:** that ledger records the unit-separation repair **closed** against D2 1.11.
- **F625-01:** the ledger records **owner-decided editorial debt**, following D-135; the defective unit cell remains, with the defining equation governing.
- **F-D122-01:** D1 1.22’s ratification carries the historical-predecessor wording debt forward.

I found no additional D1/D2 tension in this bounded search. Native issues, unpublished discussions and an exhaustive historical-record search were not covered. The new blocker is bound to D4 source and release accounting; it does not challenge the scientific or numerical parent.

This final message is the authorized review record. No repository record was written; persistence remains with the coordinator.

