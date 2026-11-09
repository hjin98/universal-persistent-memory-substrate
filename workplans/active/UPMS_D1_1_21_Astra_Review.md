# UPMS D1 1.21 Review (Astra)

**Reviewer:** OpenAI family, Codex AI reviewer. Requested model: **GPT-6 Astra**; the caller supplied that identifier, which I did not independently inspect.  
**Harness:** Codex read-only tool harness, repository-local shell tools and Python 3. No subagents.  
**Date:** 9 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Scientific-formulation skill applied.

This is outside-family review of Claude-authored text, but not blind review. Earlier OpenAI reviews were read, creating anchoring and common-family limitations.

## 1. Inputs, hashes and coverage

Paths below are relative to `workplans/active/` unless otherwise stated.

### Supplied package

All eleven hashes matched before substantive review and again at completion.

| File | SHA-256 | Match |
| --- | --- | --- |
| Repository-root `AGENTS.md` | `3fc8489e89bee1eba1d716e99a4f5c5a9e2970352c8bf62e3de5778898399272` | Yes |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` | Yes |
| `UPMS_Owner_Ratification_D4_0_41_Evidence_1_43_2026-11-09.md` | `a0ff572a229ddc791dfd0d0677124aa1af5cd6eaee12c6235a93858c1bac9bef` | Yes |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` | Yes |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_21.md` | `e89e3fc985c56bc978b2ad9578c34c17280d692a20f6ad71676042e2992c1a8e` | Yes |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_21_Change_History.md` | `1872076e8eb50ac7578908984ee002d28d54cd436ec39abd2f155b66298a5024` | Yes |
| Repository-root `history/SEMANTIC_EVOLUTION.md` | `e568de15ce0e10321ccf0840a437c2e5389b361e58be475b8516ea80f8bd3d53` | Yes |
| `UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` | Yes |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Yes |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` | Yes |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_41.md` | `302bc3e637fe27e479be60d5bcf8072a609268b1b76de8a1c5b46a44135d64e0` | Yes |

### Additional project sources

“Computed” means a local identity was established without a supplied comparison hash. “Matched” means the digest also matched a reference inspected in the package.

| File | SHA-256 | Check |
| --- | --- | --- |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` | Computed |
| `UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` | Computed |
| `UPMS_D4_0_39_Retrieval_Design_Astra_Review.md` | `88100df977a53a501656e31db7dade6c2b26c907834bc8d0a37d479dfb1359e2` | Matched |
| `UPMS_D4_0_40_Retrieval_Repairs_Astra_Review.md` | `7b8400b38330f2ced6aa0a4365f42d0d0adde9bf999a8d7a7077b4aafd4ddaed` | Matched |
| `UPMS_D4_0_41_Bench_Repairs_Astra_Review.md` | `de2c5b9217fbda905fa8e918e41f5131ea7f8d9b925929b1ef151373c78e19e5` | Matched |
| `UPMS_Candidate_6_1_Same_Family_Review.md` | `f1ff9606f256f60a39394d7eb6e0485f0d137f1cda740fffb81fdcbe2d942592` | Computed |
| `UPMS_Candidate_6_4_Independent_Review.md` | `82941db24d9213921e03b6732d4101d4a58984891bd109d6da53fc4de645d5b6` | Computed |
| `UPMS_Theory_Evidence_Proposal_v0.1_Independent_Review.md` | `cf7433bf6fe7225ef096971ce2ec3e6b4c4af7c2f7776a66fc9b891da79b79b1` | Matched |
| `UPMS_Theory_Evidence_Formulation_D1_Change_History.md` | `33964980ef9b7783a92b3fdcbf50ea3d105a44b8c9212c104a5f4a2ab4b9623f` | Computed |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_6_Change_History.md` | `80f6438fb45b964e2fee992b6dd45939f547a59e4b126a30ec675dcdb7c34f05` | Computed |
| `UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` | Matched |
| `UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` | Matched |

**Reading coverage.** AGENTS, both supplied ratifications and map W were read directly. Both D1 files were compared across all bytes. Semantic review concentrated on D1’s authority metadata, definitions of person/work/channel, principles, attribution and anonymity rules, F-19/F-20/F-20a, §7, §§8–10, inspectability, dependency/open-item records, §16 and appendices. Consumer review covered core §§9.13 and 10.1–10.2, its authorship-related delegation text, D2 §§5–6 and the operational-quantity restriction, and D4 §9.7, especially item 4.

History and earlier reviews were read by relevant entry, finding and disposition. The remaining D1 standing/warrant machinery, unrelated core/D2/D4 sections, complete historical reviews, anonymous-review annex, original owner conversations, implementation, model weights and operational evidence were **not independently re-reviewed**. Hashing a file does not imply reading every passage.

The scientific-formulation skill and its formulation, semantic-definition and project-memory references supplied review discipline. The memory registry supplied historical orientation only; current authority was rebound from repository files.

## 2. SERIOUS CHALLENGE

### SC-D121-01 — Blocking: the stated permutation check does not establish the uniformity claimed for it

**Owner:** D1. D2 should realize a corrected criterion, not decide what person-dependent behavior the criterion permits.

**Location:** D1 1.21 §7.2, F-39, line 472, beginning “Uniformity is checked, not assumed”; map W, W.6.

The policy prohibitions are substantially stronger than the proposed observation: unchanged **order** for queries naming no person. That observation can miss an actual query-independent person prior, and the unconstrained tolerance can accept a consequential identity-induced ordering change.

#### Counterexample A: a prohibited prior passes every permutation of the fixture

For a query naming no person, let the content-only scores of two works be 100 and 90. Add a prohibited author boost:

```text
score(q, w) = content_score(q, w) + boost(author(w))
boost(Alice) = 1
boost(Bob)   = 0
```

The complete permutation set is:

| Authors of works 1 and 2 | Scores | Order |
| --- | --- | --- |
| Alice, Bob | 101, 90 | 1, 2 |
| Bob, Alice | 100, 91 | 1, 2 |

The test passes at **zero tolerance**, despite the query-independent person prior. Changing the second content score to 99.5 makes that same prior reverse the order after permutation. I executed these four arithmetic cases.

This is **not** an implementation satisfying all of F-39: the prior explicitly violates its prose. It is a counterexample to treating the prescribed check as evidence that the prohibition or uniformity has been established. A future D2 could add discriminating fixtures and other checks, but F-39 does not state that passing its check is insufficient.

#### Counterexample B: a small aggregate tolerance can permit the first result to change

For 1,000 works, swapping only the first two results has normalized pair-disagreement distance:

```text
1 / choose(1000, 2) = 0.000002002002…
```

A method declaring tolerance `0.00001` accepts that swap. Nevertheless, the first result changes solely because author identities were exchanged. The candidate neither fixes what “within a tolerance” measures nor constrains it to numerical or stochastic error rather than systematic author effects.

**Why this is material.** The revision introduces authorship into a previously excluded ranking path and specifically presents an operational check as its safeguard. D1 must define the protected behavior and the limits of that evidence. Choosing a numerical implementation belongs to D2; choosing how much systematic person preference is acceptable is not merely a numerical choice.

**Bounded repair.**

- Describe permutation testing as a bounded falsification check, not sufficient proof of absence of person priors.
- State the semantic invariance that must hold, including which inputs and outputs are compared and which legitimate query–author relations may change results.
- Require the method’s evidence to discriminate author effects with equal or near-equal content relevance, and to examine the actual score/selection paths where applicable.
- Limit tolerances to a justified error envelope; passing an aggregate rank metric must not excuse systematic person-dependent preference.
- Require an accepted D2 realization and its stated evidence limits before enabling authorship-bearing retrieval.

This challenge concerns **candidate 1.21’s new verification contract**. It does not challenge D-162’s distinction between relevance and reputation or establish a new defect in accepted D1 1.20.

## 3. Other findings

### F-D121-02 — Major: the query exemption and “same computation” leave the permitted dependence underdefined

**Location:** F-39, line 472: “same computation for every person,” “query’s own terms,” and “a query that names no person.”

**Concrete counterexample.** Consider the request:

> Find Alice’s or Bob’s notes about the failed experiment.

Both people are explicitly named. A shared learned reranker can process every work through identical code while favoring one name through learned associations. No separately indexed per-person parameter is necessary. The prescribed permutation check does not apply to this query.

This does not make reputational preference lawful under the opening guard. It means that identical computational machinery and the proposed test do not distinguish the lawful author match from the unlawful preference.

The predicate also lacks a declared treatment of:

- “What did I say?” or “Find that reviewer’s notes”;
- an institution such as *Nature* used as a venue versus the ordinary word;
- a person mentioned incidentally rather than requested as an author.

Definition 16.11 and F-51 already provide versioned, attributed resolutions. F-39 does not say whether those resolutions determine its exemption.

**Bounded repair.** Define the permitted author dependence through the request’s resolved author constraints or relations, using existing resolution semantics and an explicit ambiguity policy. State that naming any person does not exempt all other author effects. Add a corresponding check for named-person queries—for example, consistent renaming of the query referents and work identities while preserving their relations. Explicitly include shared pretrained weights and feedback-derived features in the prohibition when they encode reputation.

This belongs in the same D1 repair as SC-D121-01. It does not require a new identity registry.

### F-D121-03 — Medium, nonblocking independently: the relevance exception collides with the document’s assessment vocabulary

**Location:** F-39’s first and last assessment restrictions, line 472; Definition 16.3, lines 681–686.

Definition 16.3 explicitly classifies relevance—whether an item bears on the query—as an **assessment**. F-39 says authorship never enters a work’s assessment, then permits authorship to enter that work’s relevance.

**Concrete counterexample.** An assessor states that a work bears on “Alice’s account of the experiment” partly because Alice authored it. One reading applies the relevance permission; another applies the categorical assessment prohibition. Treating the permission as an operational ordering exception avoids the conflict, but the text does not expressly make that distinction.

**Bounded repair.** Specify whether the exception concerns operational retrieval matching/ordering only, or also Definition 16.3 relevance judgments. Explicitly preserve the bans on authorship-based evidential, source-quality and standing assessments. Do not rely on the word “assessment” silently having different scopes.

### F-D121-04 — Low: successor metadata retains contradictory predecessor statements

**Location:** D1 1.21 lines 3, 5, 18, 21, 42 and §13 line 637.

**Concrete counterexample.** Line 3 identifies revision 1.20 and succession from 1.16; line 5 first says 1.16 remains accepted-current and later says 1.20 governs. A reader following the first authority statement obtains a different predecessor from the new status sentence and map W.

The ratification record resolves actual authority, so this is not a reason to reopen accepted D1 1.20.

**Bounded repair.** In a new revision, label the inherited chronology as historical and make the current revision/predecessor fields consistently identify 1.21/1.20. Update the change map accordingly.

## 4. D-32, consumers and scope

### Person-level reputation and other requested attacks

| Attack | Assessment |
| --- | --- |
| Speaker label embedded with text | Conditional permission is proposed, but a common encoder and a passing permutation fixture do not establish compliance. No actual embedding model was tested. |
| Learned reranker | Shared weights can carry identity associations. The per-person-parameter prohibition alone is insufficient; F-D121-02 applies. |
| Retrieval feedback | An author click-rate boost remains expressly prohibited. Feedback routed through shared learned features still needs the same semantic check; renaming it “relevance” does not authorize reputation. |
| Aggregation across queries | The unchanged prohibition on computing person-level quantities and author-comparison views blocks such aggregation. Repeated reader-side compilation remains a disclosed residual, not a newly authorized product feature. |
| Institutions and venues | Definition 2.14 and F-41 preserve their treatment as persons. The query-resolution ambiguity also applies to their names. |
| Agent principals as channels | F-41 retains the technical-channel distinction and forbids proxy assessment of the human overseer. This revision does not authorize the deferred channel-assessment capability. |
| Anonymous review | The explicit ban on sealed or withheld identity entering retrieval preserves the relevant F-20a boundary. No new sealed-identity permission was found. This is not qualification of the anonymity implementation. |

### Consumers

Core 6.26 §9.13, §10.2 and its delegation restriction, and D2 1.11 §6 remain **stricter than the proposed permission**, not semantically invalid because of it. A permission to use authorship does not oblige them to use it.

D4 0.41 §9.7 item 4 explicitly excludes added author, speaker and addressee identity from embedded text. Its relevant restriction conforms under either D1 version.

Even after a repaired D1 successor is ratified, **D1 permission alone would not authorize a speaker-bearing D4 header**. The accepted D2/D3 prohibitions would require their own revisions. The earlier D4 0.39 finding is not retroactively overturned.

### Scope and replay

Map W contains seven replacements. Each old passage occurred exactly once when applied in order. The reconstructed bytes equal D1 1.21 exactly:

```text
e89e3fc985c56bc978b2ad9578c34c17280d692a20f6ad71676042e2992c1a8e
```

The complete diff contains only the F-39 clause and the stated title, date, status, authorship/change-map and Appendix A metadata changes. No other normative body changed. Exact replay does not resolve the semantic findings above.

## 5. Recorded-tension search

I searched local `workplans/` and `history/` for F-39, D-32, R-17, F-A39-01, person-level/person-quality ranking and authorship-ranking references. I followed relevant hits into predecessor reviews, D1 change histories, the findings ledger, consumer contracts and ratifications.

The native GitHub issue query failed with `error connecting to api.github.com`. No issue-system result is claimed. Unmatched terminology, inaccessible issues, original conversations and the complete historical archive remain coverage limits.

The identities below are the **asserters recorded in the documents**, not independently authenticated operator identities. Applicability assessments in the last column are proposed by this Codex reviewer and do not alter the source records.

| Tension and binding | Recorded entries inspected | Applicability to 1.21 |
| --- | --- | --- |
| **R-17**, D1 F-39/core §9.13 author-assessment lists | Claude Opus 5.5’s 6.1 review raises it; Codex’s 6.4 review says **Defeated**; Astra’s 6.25 ledger says **closed**; Claude’s map W says **applicable and preserved** | Applicable; the specific protection remains. No reopening of the author-assessment-list defect established. |
| **TE-R12**, person proxies under D-32/F-41 | Original Codex proposal review raises it; Claude’s 6.1 review says **Partly resolved**, with R-17 remaining; Codex’s 6.4 review says **Defeated within stated product limits**; Astra’s ledger says **closed**, explicitly not complete semantic detection of proxies | Applicable. Retained bans survive; the newly permitted ranking path requires the review in SC-D121-01/F-D121-02. |
| **TE-R13/R-09**, sealed-identity inference | Original Codex review raises TE-R13; 6.1 records **Open**; 6.4 records **Partial/open**; Astra’s ledger records **owner-decided**, with D-79/D-85 and the appointment-refusal residual | Applicable boundary preserved. No new permission to use sealed identity; no requalification of the accepted residual. |
| **R-18**, person tagging presented as complete enforcement | Claude’s 6.1 review raises it; Codex’s 6.4 review says **Defeated as an overclaim**; Astra’s ledger says **closed**, retaining “partly a norm” | Relevant warning against treating the new check as complete enforcement. |
| **F-A39-01**, D4 0.39’s speaker-bearing header under D1 1.20, core and D2 | Astra’s 0.39 review: **Blocking**; 0.40: **Closed** by removing identity; 0.41 retains that closure; Claude’s map W: **applicable** | Historical finding remains valid. Current D4 repair remains applicable. A future header needs revised lower-domain authority as well as D1 permission. |
| **D1-F1**, authorship prohibition versus identity relations | Claude’s retained findings in D1 map 1.6 identify the literal conflict and record F-20 as its repair | Relevant precedent for F-D121-03; the new relevance permission needs similarly explicit scope. |

The broader ledger’s old open R-19/R-20 entries have subsequent item-level and core-6.26 dispositions; I did not treat the older ledger as their final status. D-148/D-149’s deferred theory and SSDS obligations and D1 §15 remain outside this one-clause decision.

## 6. Decision and review disclosures

**NO-PASS for D1 1.21 as the successor of D1 1.20.**

The blocking basis is **SC-D121-01’s concrete counterexamples to the new verification contract**, reinforced by F-D121-02’s undefined query exemption. The prohibition on reputation is retained; the proposed check does not adequately establish the newly claimed uniformity. Repair can preserve D-162’s intended distinction and remain local to F-39, its terminology and metadata.

- **Material findings:** SC-D121-01 and F-D121-02 through F-D121-04, as stated above.
- **Realized results:** I produced hash checks, exact change-map replay and synthetic arithmetic diagnostics. I produced no UPMS retrieval, embedding, feedback-training, anonymity or user-study results. This record is documentary evidence for the successor decision, not operational qualification.
- **Variants:** Two synthetic base-score configurations were evaluated under both author assignments, giving four score/order cases, plus one aggregate-tolerance calculation. These were constructed adversarial witnesses, not sampled performance data. Multiple documentary attack scenarios were considered; no model, pipeline or parameter winner was selected, and no held-out data were used. Earlier authors’ search histories were not reconstructed.
- **Inspectability:** D1 §11 retains its material-record/readership statements and within/beyond-deliverable markings. This review accepts no additional product surface and changes no retention or projection behavior.
- **Mutation boundary:** No file was created, edited, renamed or deleted. This final response is the review record for the caller to save.

D1 1.20 remains accepted-current. Technical review does not ratify a successor, pass Gate 0, qualify an implementation or authorize deployment.

