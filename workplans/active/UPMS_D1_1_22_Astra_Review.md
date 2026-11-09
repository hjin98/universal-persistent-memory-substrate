# UPMS D1 1.22 Review (Astra)

**Reviewer:** OpenAI family, Codex AI reviewer. Requested model: **GPT-6 Astra**; this model identifier is supplied by the caller, not independently attested by this review.  
**Harness:** Codex read-only shell tools and Python 3. No subagents.  
**Date:** 9 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Scientific-formulation skill applied.

This is outside-family review of Claude-authored text, but not blind review. Reading the earlier OpenAI-family reviews introduces anchoring and common-family limitations.

## 1. Files, hashes and review boundary

Paths are relative to `workplans/active/` unless stated otherwise.

### Supplied package

All five supplied hashes matched at entry and completion.

| File | SHA-256 |
| --- | --- |
| `UPMS_D1_1_21_Astra_Review.md` | `faa19bbada17693e9429ca247341e3786b77ed2c693f385af7ba4bac439055fe` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_21.md` | `e89e3fc985c56bc978b2ad9578c34c17280d692a20f6ad71676042e2992c1a8e` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22_Change_History.md` | `5335d1b51f6cfaa6753f217032cdf9d393324d7cce5bd5313958a06619a3aef6` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |

I also rechecked **all 23 file-digest entries in §1 of the hash-bound 1.21 review**. All matched, including map W, the ratifications, semantic history, D2 1.11, core 6.26, D4 0.41 and the earlier review records. That manifest is incorporated by reference; unchanged hashes do not imply full rereading.

### Additional historical excerpts inspected

These hashes were computed locally.

| File | SHA-256 |
| --- | --- |
| `UPMS_Candidate_6_2_Same_Family_Review.md` | `255bf6a844f8b17caaf39eed531156d1aa600efcb2dbbdb9a16b2909a24742b9` |
| `UPMS_Candidate_6_5_Independent_Review.md` | `92ddcda5861711af8cdcdbd43a1b938767ab871cadd7ab6dbfbc8a8c8f2eb515` |
| `UPMS_Candidate_6_6_Independent_Review.md` | `ac282071dbe79aa61262b70237a5f6e981ddb156a44e652dfb422eb1f0cc39f4` |
| `UPMS_Candidate_6_7_Independent_Review.md` | `2daf7af963f31508166e180ebd5d5a7db0024885a984d270525e976edac06168` |
| `UPMS_Candidate_6_8_Independent_Review.md` | `a5afb292830c940b3234caedec0e0827d5e5ba4ed266b076e0a28b5b0e2593ad` |
| `UPMS_Candidate_6_9_Independent_Review.md` | `6c46d9aa8b6179ad8b91df4cfbcfa51cf3ffbe2aca257ed555c902659bfd2b12` |
| `UPMS_Gate0_Specification_1_7_Independent_Review.md` | `7b354bdf2a1d90c79af849bd8c326ca233410b7d8170ea66a876d8feb63ef0e0` |
| `UPMS_Owner_Decisions_6_4_Review_2026-11-04.md` | `20144a3a92753313d1163378c3bdf338509a0910962bdb44fd38f458104c9671` |

Repository HEAD was `8e9332ab2f9bf7584aa31e35f25d919193e6ba6c`.

**Coverage:** complete byte comparisons and replay of maps W/X; semantic review of F-39 and its interactions with person/channel definitions, F-19/F-20/F-20a, F-40/F-41, §11, Definition 16.3, Definition 16.11, F-43 and F-50/F-51; relevant consumer clauses, ratifications and tension records. The unchanged formulation as a whole, implementation, actual encoders/rerankers, training data and operational evidence were not independently requalified.

No files were written, created, renamed or deleted. This response is the review record for the caller to save.

## 2. SERIOUS CHALLENGE

**None newly established within this review’s scope.**

SC-D121-01’s concrete counterexamples no longer defeat the revised contract. Identity neutrality is now a normative requirement over selection, order and scores, while finite checks are expressly bounded falsification evidence.

## 3. Findings

### F-D122-01 — Low, nonblocking: one historical predecessor label remains unqualified

**Location:** D1 1.22 §0.1, line 35, the row for D1 candidate 1.15. Compare line 18.

**Observation and counterexample:** Line 18 correctly calls 1.21 the “Immediate candidate predecessor”; line 35 still calls 1.15 the “Immediate predecessor.” A reader extracting the immediate-predecessor rows obtains two different revisions.

The current authority fields otherwise consistently identify **1.22 as the candidate and 1.20 as its accepted predecessor**. The ratification independently settles accepted authority. This residue therefore does not create a material authority ambiguity.

**Bounded repair:** In a subsequent revision, label the 1.15 row “Historical predecessor of 1.16” and include that replacement in its change map. Preserve the frozen 1.22 file.

**Asserter/status:** Codex AI reviewer; proposed editorial finding. Revisit when that metadata is next revised.

**Material findings:** No new material defect was established. F-D122-01 is editorial.

## 4. Repair dispositions and falsification results

| Prior finding | Disposition for 1.22 | Basis |
| --- | --- | --- |
| **SC-D121-01** | **Closed for this successor review** | F-39 compares selection, order and scores; forbids systematic identity effects within the tolerance; requires discriminating evidence and accepted D2 realization before enablement; denies that passing checks proves universal compliance. |
| **F-D121-02** | **Closed** | Author dependence is restricted to resolved author relations under Definition 16.11/F-51. Ambiguity is exposed, incidental mention grants no relation, and naming someone grants no general exemption. Shared learned weights and feedback-derived features are explicitly covered. |
| **F-D121-03** | **Closed** | F-39 expressly separates operational matching/ordering from Definition 16.3 relevance judgments. The latter remain assessments and gain no authorship-based relevance exception. F-20’s existing identity-relation allowance remains explicitly retained. |
| **F-D121-04** | **Substantially closed; minor residue F-D122-01** | Current revision, accepted predecessor and historical status are corrected in the principal fields and §13. The residual 1.15 label is nonblocking. |

### Counterexamples A and B

**A — fixed author boost:** With content scores `(100, 90)`, the former boost produces `(101, 90)` before renaming and `(100, 91)` afterward. Order remains unchanged, but scores differ. The new score invariant rejects it. With the second content score changed to `99.5`, both the scores and order expose the defect. I reran these arithmetic cases.

**B — aggregate tolerance:** The first-two swap among 1,000 results still has pair-disagreement fraction `1/499500`, below `0.00001`. Under 1.22, that calculation cannot excuse a systematic identity-caused change: the tolerance is restricted to arithmetic and stochastic variation. The method must justify its error envelope; a small aggregate rank distance alone supplies no permission.

### Named requests, learned models and ambiguity

- **“Alice’s or Bob’s notes”:** Both resolved referents rename with the works’ authors. An identity-specific learned preference that changes scores from `(11, 10)` to `(10, 11)` fails neutrality even though both names occur in the request. This is a constructed witness, not an executed learned model.
- **“What did I say?”:** The resolved asker identity participates in the transformation. The absence of a literal name creates no exemption or prohibition.
- **“A reply to Bob’s note”:** The author relation can identify the referenced note, while the reply edge remains a work-to-work relation. Renaming preserves that relation and the selected reply.
- **Incidental mention:** “Discuss Alice’s argument” does not automatically authorize preferring works authored by Alice. Only the relation actually resolved from the request is permitted.
- **Venue versus ordinary word:** F-41 includes venues among persons. A resolved venue relation receives the same treatment as other author relations; the ordinary word “nature” supplies none. An ambiguous interpretation must expose its candidates.
- **Shared weights and feedback:** Identical code or a shared parameter tensor no longer suffices as a compliance argument. The prohibition concerns the identity-dependent effect.
- **Sealed identity:** The explicit visibility restriction remains. Neither resolution nor the neutrality requirement authorizes using an identity withheld from the reader.

### Is identity neutrality well defined and realizable?

**Yes, at the D1 level needed here.** The comparison changes person identities in recorded authorship and resolved author relations consistently, preserves the request’s words and the relation structure, and compares the same work items’ selection, order and operational scores. It is a counterfactual comparison over resolved inputs; it is not an instruction to reinterpret the unchanged words afresh and discard the transformed resolution.

An injective renaming preserves equality:

```text
author(w) = requested_person
iff
rename(author(w)) = rename(requested_person)
```

Thus an author filter or relation match can remain invariant while content-based ordering and a work-ID tie-break remain unchanged. Legitimate author relations are not prohibited merely because identity-specific boosts are prohibited.

I exercised this construction in a small deterministic toy: four works, three person identifiers, equal/near-equal content scores, a reply edge, seven request-relation scenarios, and all six permutations. **All 42 comparisons preserved selection, order and scores exactly.** This supports realizability of the relation-based contract; it does not establish compliance of UPMS or a pretrained model.

Neutrality is also **not sufficient by itself** to establish D-32 compliance. For example, an author-publication-count boost could survive consistent renaming. It remains forbidden by the independent bans on person-level quantities and authorship dependence outside the request’s resolved relations. The revised evidence language appropriately prevents treating the permutation check as the whole policy.

## 5. Scope, consumers and exact replay

Map W contains **seven replacements**; map X contains **fourteen**. Every old passage occurred exactly once when applied in order.

- W applied to 1.20 reproduced 1.21 exactly:  
  `e89e3fc985c56bc978b2ad9578c34c17280d692a20f6ad71676042e2992c1a8e`
- X applied to that result reproduced 1.22 exactly:  
  `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26`

The complete 1.20→1.22 diff changes **F-39 and metadata only**. Metadata includes the title/date/status, authorship account, predecessor rows, change-map references, §13 dependency identities and Appendix A coverage. Definitions 16.3/16.11 and F-51 were not silently changed.

D2 1.11 §6 and core 6.26 §§9.13/10.2 retain stricter authorship exclusions. D4 0.41 retains its header without added person identity. These remain conforming restrictions; the new D1 permission does not compel their relaxation or authorize bypassing them.

D1 §11 retains its material-record, reader, routine-question and inspectability distinctions. This review accepts no product surface marked beyond the requested deliverable.

## 6. Recorded-tension search beyond the previous review

I independently searched local `workplans/` and `history/` for F-39, D-32, person-level reputation, authorship ranking, identity neutrality and the relevant finding identifiers. I followed matches into original reviews, intervening reviews, change histories, closure records, decisions and accepted consumer clauses. I also inspected rename-following Git history for D1 1.20–1.22, which reaches the earlier formulation revisions.

The GitHub issue query failed with **`error connecting to api.github.com`**. Native issues, original owner conversations, unmatched terminology and a full review of every historical record remain coverage limits.

For the principal tension records, inspected Git commits attribute the files to account **`hjin98`**. That does not authenticate which human or agent wrote an entry or establish dispositioning authority. The agent identities below are the records’ content-stated asserters.

| Binding/tension | Recorded status and applicability entries inspected | Assessment for 1.22 |
| --- | --- | --- |
| **R-17**, F-39/core author-assessment lists | Claude’s 6.1 review raises it; 6.2 says **Repaired**. Codex’s 6.4 review says **Defeated**; Astra’s 6.25 ledger says **closed**. Claude’s W/X assessments say **applicable and preserved**. | Protection remains applicable and unchanged. This review relies on those bounded recorded dispositions, not on a new closure of the historical home. |
| **TE-R12**, D-32/F-41 person proxies | Original Codex review raises it; Claude’s 6.1 says **Partly resolved**, 6.2 **Resolved**. Codex 6.4 says **Defeated within stated product limits**; 6.5–6.8 retain those limits. Astra’s ledger says **closed**, expressly excluding complete proxy detection. Map X says **applicable and preserved**. | No renewed proxy permission found. Neutrality remains only one part of the guard. |
| **TE-R13/R-09**, sealed-identity inference | Original Codex review raises TE-R13; Claude 6.1 says **Open**, 6.2 **Mostly resolved** with residuals. Codex 6.4 says **Partial/open**. D-79 records the appointment-refusal exception; 6.5–6.9 retain it. Astra’s ledger says **owner-decided**. Map X says **applicable; boundary preserved**. | No new retrieval permission for sealed identity. Existing residuals are neither removed nor requalified. |
| **R-18**, completeness of person-guard enforcement | Claude 6.1 raises it; 6.2 says **Repaired**. Codex 6.4 says **Defeated as an overclaim**; Astra’s ledger says **closed** with the normative/fallible boundary. Map X says **applicable; heeded**. | The revised falsification-evidence language preserves that limit. |
| **F-A39-01**, D4 speaker-bearing embedding header | Astra 0.39: **Blocking**; 0.40: **Closed** by removing identity; 0.41 retains closure. Map W says **applicable**; map X says **applicable**, noting literal names generally fail neutrality. | Historical finding and repaired D4 remain valid. Future authorship-bearing retrieval needs revised downstream authority and evidence. |
| **D1-F1**, assessment prohibition versus identity relations | Claude’s retained D1 findings in map 1.6 record the conflict and F-20 repair. Map X marks it **applicable**, as a scope precedent. | The operational/assessment distinction is now explicit; F-20 remains retained. |

These are proposed revision-scoped assessments by this Codex reviewer, not mutations of the original records’ statuses. No additional unresolved tension specifically defeating this F-39 repair was found within the searched scope. D1 §15 and the broader deferred obligations retain their existing dispositions.

## 7. Decision and disclosures

**PASS for D1 1.22 as the successor of D1 1.20**, within this bounded repair review, with nonblocking editorial finding **F-D122-01**.

The PASS rests on verified identities, exact W/X replay, complete diff inspection, rejection of both prior counterexamples, examination of named/implicit/ambiguous author relations, preservation of assessment and confidentiality boundaries, a realizability construction, consumer compatibility and the disclosed tension search.

- **Material findings:** None newly established. The prior material repair obligations are closed for this successor review; the minor metadata residue remains.
- **Realized results:** I produced hash/replay diagnostics and synthetic arithmetic/relation checks, and prepared documentary gate evidence. I produced or reviewed no actual UPMS retrieval, embedding, training, anonymity or user-study results. Materiality was judged by whether a defect could change permitted person dependence, assessment meaning, confidentiality, authority identity or successor scope.
- **Variants:** One relation-based toy was exercised across seven scenarios and six renamings each. Two boost-score configurations were evaluated under two author assignments, plus one aggregate-tolerance calculation. A named-query biased-reranker pair was considered conceptually. These were adversarial constructions, not performance selection; no held-out data or trained-model variants were used. Earlier authors’ search histories were not independently audited.
- **Retention/projection:** No product retention or projection change. The diagnostic results and limitations are reported here.
- **Authority limit:** This is technical review, not owner ratification, Gate 0 passage, downstream revision approval or runtime qualification. Accepted-current D1 remains 1.20 until the owner ratifies a successor.

Memory supplied review discipline and historical orientation only; the authority and evidence used for this decision were checked against current repository files.

