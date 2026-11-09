# UPMS D1 Formulation, Change Map W (Candidate 1.20 → 1.21)

9 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.21 refines one clause of F-39 under owner decision D-162 (`UPMS_Owner_Ratification_D4_0_41_Evidence_1_43_2026-11-09.md`): the guard is against person-level reputation, so authorship may enter a work's relevance to the query at hand, uniformly and query-conditioned, and never as a person-level prior or per-person parameter. Every other rule of 1.20 is kept. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

**Predecessor tensions searched** (the scientific-formulation duty for revising D1): F-39 and D-32 in `history/SEMANTIC_EVOLUTION.md`, the core 6.25 findings closure ledger (R-17, "Author search becomes a person-quality ranking", closed under F-39 and core §9.13), the D1 change histories, the three Astra reviews of the 9 November retrieval design (F-A39-01 relied on the clause), and core 6.26 §9.13 and D2 1.11 §6. Assessment, proposed by the author (Claude, AI): R-17 is **applicable and preserved**, since author search still returns works without assessment values and no person-level quantity is produced; F-A39-01 is **applicable**: under 1.21 a speaker label in an embedded header is admissible only under the uniformity and query-conditioning of the refined clause, and D4 0.41, which embeds none, conforms either way. Core §9.13 ("retrieval-ranking features exclude authorship") and D2 §6 ("authorship never") stay stricter than 1.21 requires; that is a conforming concretization, revisable only by their own revisions.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_21.md` | `e89e3fc985c56bc978b2ad9578c34c17280d692a20f6ad71676042e2992c1a8e` |

## Edits

### W.1 title

Was:

````text
# UPMS Theory–Evidence Memory: D1 Formulation (Candidate 1.20)
````

Now:

````text
# UPMS Theory–Evidence Memory: D1 Formulation (Candidate 1.21)
````

### W.2 Kind

Was:

````text
and map V (1.19 → 1.20, `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20_Change_History.md`); maps B to R
````

Now:

````text
map V (1.19 → 1.20, `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20_Change_History.md`) and map W (1.20 → 1.21, `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_21_Change_History.md`); maps B to R
````

### W.3 Date

Was:

````text
**Date:** 5 November 2026
````

Now:

````text
**Date:** 9 November 2026
````

### W.4 Status

Was:

````text
No file is accepted by being in the repository.
````

Now:

````text
Revision 1.21 is the proposed successor of the accepted-current 1.20 (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`), which governs until 1.21 is ratified: it refines F-39's retrieval clause under owner decision D-162, so that the guard concerns person-level reputation, not relevance (map W). No file is accepted by being in the repository.
````

### W.5 Author

Was:

````text
Revisions 1.18 to 1.20 answer the Codex reviews of 1.17 to 1.19 under the owner's delegation of the revise-and-review cycle.
````

Now:

````text
Revisions 1.18 to 1.20 answer the Codex reviews of 1.17 to 1.19 under the owner's delegation of the revise-and-review cycle. Revision 1.21 follows the owner's instruction of 9 November 2026 recorded as D-162 ("The 'ranking' that D1 forbids is only for reputation … I would suggest you refine that meaning").
````

### W.6 F-39 retrieval clause

Was:

````text
Authorship is never an input to a work's assessment, to a source assessment or to retrieval ranking.
````

Now:

````text
Authorship is never an input to a work's assessment or to a source assessment. **In retrieval, the guard is against reputation, not against relevance** (D-162): authorship may enter only a work's relevance to the query at hand, and only by the same computation for every person, as an exact filter or route the asker states (works by `π`) or as part of a work's recorded context compared with the query's own terms. Only an identity the reader may already see on the work can enter; a sealed identity (F-20a, D-33) or one withheld from the reader never does. It never enters as a query-independent prior, boost or weight attached to a person, nor through any parameter trained, tuned or calibrated per person, and no relevance value is stored or shown as a value about a person. Uniformity is checked, not assumed: permuting author identities among works leaves the order of works for a query that names no person unchanged within a tolerance stated by the method that uses authorship (D2). Scores about something other than a person, such as relevance to a query, cost or freshness, are otherwise outside this guard.
````

### W.7 Appendix A

Was:

````text
- **Anchoring:** every revision from 1.1 to 1.20 was written by the same author
````

Now:

````text
- **Read directly (1.21):** D-32's record in `history/SEMANTIC_EVOLUTION.md`; core 6.26 §9.13; D2 1.11 §6; the core 6.25 findings ledger's R-17; the three Astra reviews of the 9 November retrieval design.
- **Anchoring:** every revision from 1.1 to 1.21 was written by the same author
````
