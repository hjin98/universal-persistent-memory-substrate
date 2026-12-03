# UPMS Retrieval-and-Scale Annex, Change Map (Candidate 6.28 → 6.31)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 6.31 states rulings of owner decisions D-196 and D-205 (`UPMS_Owner_Decision_Open_Rulings_2026-12-03.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_Architecture_Manual_Review_Candidate_6_31_Annex_Retrieval_Scale.md` | `479f2fdd1a9fa4a88c0aec70c9b71dec6993060b2c2550ecdf499b2485675aee` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| D-205 B1 | R6 item 3 |
| D-205 B2 | R15 |
| D-205 B3 | R4 |
| D-196 (the annex statement D4 reading R-39 left owed) | R14 item 1, T159 |

## Edits

### AN.1 title

Was:

````text
# UPMS Architecture Manual, Review Candidate 6.28: Retrieval-and-Scale Annex

````

Now:

````text
# UPMS Architecture Manual, Review Candidate 6.31: Retrieval-and-Scale Annex

````

### AN.2 status

Was:

````text
**Status: proposed D3 architecture, part of review candidate 6.28; not accepted-current and not implementation-qualified.** Revision 6.28 changes only
````

Now:

````text
**Status: proposed D3 architecture, part of review candidate 6.31; not accepted-current and not implementation-qualified.** Revision 6.31 changes only R4's `via`, R6 item 3, R14 item 1, R15's delta row and T159, for owner decisions D-196 and D-205 (change map `UPMS_Architecture_Manual_Candidate_6_31_Annex_Retrieval_Scale_Change_History.md`); the annex of 6.28 stays accepted-current until it is ratified, and the core it is read with is that of candidate 6.31. Revision 6.28 changed only
````

### AN.3 status: 6.26 sentence

Was:

````text
 The annex of 6.26 stays accepted-current until this revision is ratified.
````

Now:

````text

````

### AN.4 status: core file

Was:

````text
This annex is read with the core of candidate 6.28 (`UPMS_Architecture_Manual_Review_Candidate_6_28.md`)
````

Now:

````text
This annex is read with the core of candidate 6.31 (`UPMS_Architecture_Manual_Review_Candidate_6_31.md`)
````

### AN.5 R4 via (B3)

Was:

````text
    via: original | extraction | rendering_insertion

````

Now:

````text
    via: original | extraction | declaration | tag | rendering_insertion

````

### AN.6 R6 delta (B1)

Was:

````text
3. **Delta.** Spans committed after the newest published watermark are held in a delta buffer that every plan scans exactly, or execution coverage reports them as unevaluated.
````

Now:

````text
3. **Delta.** The eligible spans that no used, published segment of the plan's own version covers are the delta: normally the newest spans, and any gap among older ones. Every plan scans the delta exactly, or execution coverage reports it as unevaluated.
````

### AN.7 R14 item 1 (D-196)

Was:

````text
Hub orientation and a small sample of similarity proposals are added, labeled.
````

Now:

````text
Hub orientation is named, labeled, and served by the overview. Similarity proposals are added, labeled, where the step carries query text; without it there is nothing to compare, and similarity is stated as not evaluated (D-196).
````

### AN.8 R15 delta row (B2)

Was:

````text
| Delta buffer | Scanned exactly by every plan; at most 10,000 spans or 60 s before publication |
````

Now:

````text
| Delta buffer | Scanned exactly by every plan. Within the bound workload and with the KMS available, at most 10,000 spans or 60 s before publication; under overload or an outage, its size and age are reported and exactness is unaffected (as T168) |
````

### AN.9 T159 (D-196)

Was:

````text
an unknown population, and labeled similarity samples;
````

Now:

````text
an unknown population, similarity stated as not evaluated without query text, and the overview named as hub orientation;
````
