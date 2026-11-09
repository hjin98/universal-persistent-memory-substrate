# UPMS Pilot Profile Binding, Change History (Candidate 0.45 → 0.46)

9 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.46 changes no binding: it names D4 0.40 and evidence 1.42, and says which embedding version the bound model serves. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_45.md` | `6e5b7f4561b5045642c7cab65b27031f2a9308f8a2ef0c9abbdc643fd7b64c94` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_46.md` | `631c32f9e201823196bbb82022ce5ed59ac7c7c67de691d089e9e694b7ef5b35` |

## Edits

### EP.46.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.45
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.46
````

### EP.46.2 Kind

Was:

````text
revision 0.45 names D4 0.39 and evidence 1.41 (D-154), with no change of binding. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_45_Change_History.md`.
````

Now:

````text
revision 0.45 named D4 0.39 and evidence 1.41 (D-154); revision 0.46 names D4 0.40 and evidence 1.42, with no change of binding. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_46_Change_History.md`.
````

### EP.46.3 Companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_39.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_41.md` (the executable evidence specification)
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_40.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_42.md` (the executable evidence specification)
````

### EP.46.4 similarity index row

Was:

````text
over the retrieval chunks of D4 0.39 §9.7, with an exact (flat) nearest-neighbour index per segment;
````

Now:

````text
over the retrieval chunks of the served embedding version of D4 0.40 §9.7 (version 1, D4 0.38's windows, until the owner ratifies the retrieval bench's adoption of another), with an exact (flat) nearest-neighbour index per segment;
````
