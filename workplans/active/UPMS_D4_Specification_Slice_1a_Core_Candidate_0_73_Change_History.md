# UPMS D4 Specification, Change Map (Candidate 0.72 → 0.73)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.73 repairs F-D205-R3-01 (`UPMS_D205_Package_Independent_3_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_72.md` | `5eb28e9ba9bba8c75ba04405015742bf21a195af928fa81956a9a65234141d47` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_73.md` | `f42bd90b16146b037be3930a2745d7bd8680c5dbdff6ff21c06c357a05f92fdd` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-D205-R3-01 | §9.7 |

## Edits

### 0.73.1 title

Was:

````text
Slice 1a-core, Candidate 0.72

````

Now:

````text
Slice 1a-core, Candidate 0.73

````

### 0.73.2 kind

Was:

````text
F-D205-R2-01 and -02. It is bound with core candidate 6.32, retrieval annex candidate 6.32, D2 candidate 1.15 and evidence candidate 1.74. Change maps:
````

Now:

````text
F-D205-R2-01 and -02. **Revision 0.73** repairs its round three (`UPMS_D205_Package_Independent_3_Astra_Review.md`): F-D205-R3-01. It is bound with core candidate 6.32, retrieval annex candidate 6.32, D2 candidate 1.15 and evidence candidate 1.75. Change maps:
````

### 0.73.3 change maps

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_72_Change_History.md`;
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_73_Change_History.md`;
````

### 0.73.4 parents

Was:

````text
**For revisions 0.70 to 0.72:**
````

Now:

````text
**For revisions 0.70 to 0.73:**
````

### 0.73.5 bound with

Was:

````text
Candidate_1_74.md` (the acceptance evidence)
````

Now:

````text
Candidate_1_75.md` (the acceptance evidence)
````

### 0.73.6 §9.7 boundaries (F-D205-R3-01)

Was:

````text
The **boundaries** are those characters, each once, and the text's end;
````

Now:

````text
The **boundaries** are the text's start, those characters, each once, and the text's end;
````

### 0.73.7 §9.7 empty text (F-D205-R3-01)

Was:

````text
     1. The first window begins at the text's start.

````

Now:

````text
     1. The first window begins at the text's start, white space before the first token included. An empty text has no window.

````
