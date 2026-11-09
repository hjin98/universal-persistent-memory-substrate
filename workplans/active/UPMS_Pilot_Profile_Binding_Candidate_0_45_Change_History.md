# UPMS Pilot Profile Binding, Change History (Candidate 0.44 → 0.45)

9 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.45 changes no binding: it names D4 0.39 and evidence 1.41, and says that the bound embedding model searches retrieval chunks and that the retrieval bench's candidate models are not bound processors. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_44.md` | `02176730d6c5807efdfe9063eb7901895d6314b14613ae9ff78d760cb8abb5cb` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_45.md` | `6e5b7f4561b5045642c7cab65b27031f2a9308f8a2ef0c9abbdc643fd7b64c94` |

## Edits

### EP.45.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.44
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.45
````

### EP.45.2 Kind

Was:

````text
revision 0.44 names D4 0.38 and evidence 1.40. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_44_Change_History.md`.
````

Now:

````text
revision 0.44 named D4 0.38 and evidence 1.40; revision 0.45 names D4 0.39 and evidence 1.41 (D-154), with no change of binding. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_45_Change_History.md`.
````

### EP.45.3 Date

Was:

````text
**Date:** 6 November 2026
````

Now:

````text
**Date:** 9 November 2026
````

### EP.45.4 Companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40.md` (the executable evidence specification)
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_39.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_41.md` (the executable evidence specification)
````

### EP.45.5 similarity index row

Was:

````text
| A similarity index | A local multilingual sentence-embedding model run on the host, with an exact (flat) nearest-neighbour index per segment; a local processor, so no content leaves the host |
````

Now:

````text
| A similarity index | A local multilingual sentence-embedding model run on the host, over the retrieval chunks of D4 0.39 §9.7, with an exact (flat) nearest-neighbour index per segment; a local processor, so no content leaves the host. The retrieval bench's candidate models and reranker (evidence 1.41 §6.10) are **not** bound processors: they run only inside the bench, and binding one needs a revision of this profile |
````
