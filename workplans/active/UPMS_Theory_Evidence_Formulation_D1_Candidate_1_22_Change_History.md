# UPMS D1 Formulation, Change Map X (Candidate 1.21 → 1.22)

9 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.22 repairs the Astra review `UPMS_D1_1_21_Astra_Review.md` (NO-PASS):
- **SC-D121-01:** uniformity is stated as identity neutrality, invariance of selection, order and scores under a consistent renaming of persons, with tolerance limited to numerical error; the check is falsification evidence, not proof;
- **F-D121-02:** permitted dependence is limited to the request's resolved author relations, and naming a person exempts nothing else;
- **F-D121-03:** relevance judgments under Definition 16.3 stay assessments that never use authorship, and only operational matching and ordering is affected;
- **F-D121-04:** the metadata names 1.20 as the accepted predecessor and marks the earlier account as historical.

Every other rule of 1.20 is kept. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

**Predecessor tensions** (assessed by Claude, AI, Opus 5.5; proposed until this revision's acceptance considers them): those listed in map W, with Astra's table in `UPMS_D1_1_21_Astra_Review.md` §5:
- **R-17 and TE-R12:** applicable and preserved, since no person-level quantity, author-comparison view or proxy channel is permitted;
- **TE-R13/R-09:** applicable; the boundary is preserved, since no sealed identity enters;
- **R-18:** applicable; heeded, since the neutrality check is stated as evidence, not enforcement;
- **F-A39-01:** applicable; under 1.22 a literal name embedded with a work generally fails neutrality, and D4 0.41 embeds none;
- **D1-F1:** applicable; the precedent for scoping the new permission explicitly, which F-D121-03's repair follows.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_21.md` | `e89e3fc985c56bc978b2ad9578c34c17280d692a20f6ad71676042e2992c1a8e` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |

## Edits

### X.1 title

Was:

````text
# UPMS Theory–Evidence Memory: D1 Formulation (Candidate 1.21)
````

Now:

````text
# UPMS Theory–Evidence Memory: D1 Formulation (Candidate 1.22)
````

### X.2 Kind: current identity

Was:

````text
**Kind:** Scientific Method Paper family (D1), first candidate, revision 1.20. It is the proposed successor of candidate 1.16, which the owner ratified as accepted-current (`UPMS_Owner_Ratification_D1_1_16_Core_6_17_2026-11-05.md`); candidates 1 to 1.19 stay unchanged.
````

Now:

````text
**Kind:** Scientific Method Paper family (D1), first candidate, revision 1.22, the proposed successor of the accepted-current revision 1.20 (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); candidates 1 to 1.21 stay unchanged. Historically, 1.20 was the successor of 1.16, which the owner had ratified before it (`UPMS_Owner_Ratification_D1_1_16_Core_6_17_2026-11-05.md`).
````

### X.3 Kind: map X

Was:

````text
and map W (1.20 → 1.21, `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_21_Change_History.md`); maps B to R
````

Now:

````text
map W (1.20 → 1.21, `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_21_Change_History.md`) and map X (1.21 → 1.22, `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22_Change_History.md`); maps B to R
````

### X.4 Status: current

Was:

````text
**Status:** PROPOSED D1 authority. Not accepted, not ratified; D1 1.16 stays accepted-current until this revision is ratified. Revision 1.17 added
````

Now:

````text
**Status:** PROPOSED D1 authority. Not accepted, not ratified; D1 1.20 stays accepted-current until this revision is ratified. The account of revisions 1.17 to 1.20 that follows is historical. Revision 1.17 added
````

### X.5 Status: revisions 1.21 and 1.22

Was:

````text
Revision 1.21 is the proposed successor of the accepted-current 1.20 (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`), which governs until 1.21 is ratified: it refines F-39's retrieval clause under owner decision D-162, so that the guard concerns person-level reputation, not relevance (map W).
````

Now:

````text
Revision 1.21 refined F-39's retrieval clause under owner decision D-162, so that the guard concerns person-level reputation, not relevance (map W); it had NO-PASS in Astra's review (`UPMS_D1_1_21_Astra_Review.md`). Revision 1.22 repairs that review (map X): retrieval must be identity-neutral, and authorship may enter it only through the request's resolved author relations.
````

### X.6 Author

Was:

````text
Revision 1.21 follows the owner's instruction of 9 November 2026 recorded as D-162
````

Now:

````text
Revisions 1.21 and 1.22 follow the owner's instruction of 9 November 2026 recorded as D-162, 1.22 also answering Astra's review of 1.21
````

### X.7 §0.1 predecessor rows

Was:

````text
| D1 candidate 1.19, and its review (Codex, OpenAI family) | `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_19.md`; `workplans/active/UPMS_Candidate_6_20_Independent_Review.md` | Immediate candidate predecessor; PASS for Gate 0 entry |
````

Now:

````text
| D1 candidate 1.21, and its review (Astra, OpenAI family) | `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_21.md`; `workplans/active/UPMS_D1_1_21_Astra_Review.md` | Immediate candidate predecessor; NO-PASS, repaired here (map X) |
| D1 candidate 1.20 (accepted-current) | `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md`, SHA-256 `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab`; ratified in `workplans/active/UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | Accepted predecessor; every rule kept except F-39's retrieval clause |
| D1 candidate 1.19, and its review (Codex, OpenAI family) | `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_19.md`; `workplans/active/UPMS_Candidate_6_20_Independent_Review.md` | Candidate predecessor of 1.20; PASS for Gate 0 entry |
````

### X.8 §0.1 the 1.16 row

Was:

````text
| UPMS Theory–Evidence Formulation, D1 candidate 1.16 (accepted-current) |
````

Now:

````text
| UPMS Theory–Evidence Formulation, D1 candidate 1.16 (accepted before 1.20; historical) |
````

### X.9 §0.1 predecessors paragraph

Was:

````text
1.16 is the accepted predecessor of this revision.
````

Now:

````text
1.16 was the accepted predecessor of 1.20, and 1.20 is the accepted predecessor of this revision.
````

### X.10 §7.2 F-39 retrieval clause

Was:

````text
Authorship is never an input to a work's assessment or to a source assessment. **In retrieval, the guard is against reputation, not against relevance** (D-162): authorship may enter only a work's relevance to the query at hand, and only by the same computation for every person, as an exact filter or route the asker states (works by `π`) or as part of a work's recorded context compared with the query's own terms. Only an identity the reader may already see on the work can enter; a sealed identity (F-20a, D-33) or one withheld from the reader never does. It never enters as a query-independent prior, boost or weight attached to a person, nor through any parameter trained, tuned or calibrated per person, and no relevance value is stored or shown as a value about a person. Uniformity is checked, not assumed: permuting author identities among works leaves the order of works for a query that names no person unchanged within a tolerance stated by the method that uses authorship (D2). Scores about something other than a person, such as relevance to a query, cost or freshness, are otherwise outside this guard.
````

Now:

````text
Authorship is never an input to an assessment of a work (its evidential bearing, its source assessment, its standing, or a relevance judgment under Definition 16.3) or to a source assessment. **In retrieval, the guard is against reputation, not against relevance** (D-162). Retrieval's operational matching and ordering (D2 §6, which produce no assessment) may depend on authorship only through the request's **resolved author relations**: an author constraint or relation that the asker states or that a resolution binds in the request (Definition 16.11, F-51), such as works by `π`, a reply to `π`'s note, or what the asker said. An ambiguous resolution is shown with its candidates, never settled by guessing; a person merely mentioned in the request, whom it does not relate to a work's authorship, gives no author relation. Naming a person exempts only the relation resolved from the request, never any other effect of authorship. Only an identity the reader may already see on the work can enter; a sealed identity (F-20a, D-33) or one withheld from the reader never does. **Identity neutrality.** For every request and corpus, and every one-to-one renaming of persons applied consistently to the works' recorded authors and to the request's resolved author relations, with the request's words held fixed, retrieval's selected items, their order and their scores are unchanged up to the method's stated numerical error. That error bounds arithmetic and stochastic variation only; it never absorbs a systematic difference between persons. So no prior, boost, weight, per-person parameter, shared learned weight or feedback-derived feature may let a person's identity itself raise or lower a work, whether or not the request names anyone; a person's name embedded as text with a work, which a pretrained model does not treat alike across names, therefore generally fails neutrality. **Evidence.** A method that lets authorship enter retrieval needs an accepted D2 realization before it is enabled, with evidence that discriminates author effects: renamings over works of equal or near-equal content relevance, renamings of the request's resolved referents together with the works' authors, and inspection of the score and selection paths where they exist. Passing such checks is falsification evidence within their coverage, not proof that no person-dependent effect exists. Scores about something other than a person, such as relevance to a query, cost or freshness, are otherwise outside this guard.
````

### X.11 §13 concretizations

Was:

````text
- **Concretized by:** UPMS candidate 6.21 (D3),
````

Now:

````text
- **Concretized by:** UPMS candidate 6.21 (D3), now accepted as core 6.26,
````

### X.12 §13 D2 dependent

Was:

````text
- **D2 dependent:** the D2 retrieval method candidate 1.3 (§9).
````

Now:

````text
- **D2 dependent:** the D2 retrieval method candidate 1.3 (§9), now accepted as 1.11.
````

### X.13 §13 accepted predecessor

Was:

````text
- **Accepted predecessor:** D1 1.16, ratified (`UPMS_Owner_Ratification_D1_1_16_Core_6_17_2026-11-05.md`).
````

Now:

````text
- **Accepted predecessor:** D1 1.20, ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); the recorded tensions bearing on it for this revision are assessed in maps W and X. **Historical, for revision 1.17:** D1 1.16, ratified (`UPMS_Owner_Ratification_D1_1_16_Core_6_17_2026-11-05.md`).
````

### X.14 Appendix A

Was:

````text
- **Anchoring:** every revision from 1.1 to 1.21 was written by the same author
````

Now:

````text
- **Read directly (1.22):** Astra's review of 1.21; Definitions 16.3 and 16.11 and F-51.
- **Anchoring:** every revision from 1.1 to 1.22 was written by the same author
````
