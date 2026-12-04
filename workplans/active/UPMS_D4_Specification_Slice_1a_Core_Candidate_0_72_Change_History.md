# UPMS D4 Specification, Change Map (Candidate 0.71 → 0.72)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.72 repairs Astra's round two on the D-205 package (`UPMS_D205_Package_Independent_2_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_71.md` | `b97ff525aef699d0a947de2197989f41a2f30ffe729b9c190df1eb8b6936d798` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_72.md` | `5eb28e9ba9bba8c75ba04405015742bf21a195af928fa81956a9a65234141d47` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-D205-R2-01 | §9.7: boundaries are characters, and the token position is taken again from each |
| F-D205-R2-02 | §8.3, §12.3: every tag change starts a generation; a stale entry never covers its span |
| SC-D205-R2-01, F-D205-R2-03, -04 | Evidence 1.74 |

## Edits

### 0.72.1 title

Was:

````text
Slice 1a-core, Candidate 0.71

````

Now:

````text
Slice 1a-core, Candidate 0.72

````

### 0.72.2 kind: revision 0.72

Was:

````text
SC-D205-02, F-D205-01 and F-D205-05 to -07. It is bound with core candidate 6.32, retrieval annex candidate 6.32, D2 candidate 1.15 and evidence candidate 1.73. Change maps:
````

Now:

````text
SC-D205-02, F-D205-01 and F-D205-05 to -07. **Revision 0.72** repairs its round two (`UPMS_D205_Package_Independent_2_Astra_Review.md`, NO-PASS for D4 0.71): F-D205-R2-01 and -02. It is bound with core candidate 6.32, retrieval annex candidate 6.32, D2 candidate 1.15 and evidence candidate 1.74. Change maps:
````

### 0.72.3 change maps

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_71_Change_History.md`;
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_72_Change_History.md`;
````

### 0.72.4 parents

Was:

````text
**For revisions 0.70 and 0.71:**
````

Now:

````text
**For revisions 0.70 to 0.72:**
````

### 0.72.5 bound with

Was:

````text
Candidate_1_73.md` (the acceptance evidence)
````

Now:

````text
Candidate_1_74.md` (the acceptance evidence)
````

### 0.72.6 §8.3 deferred detection (F-D205-R2-02)

Was:

````text
Detection runs, and re-analyzes those spans, once the scope's review approves the identifier's exact binding.
````

Now:

````text
Detection runs, and re-analyzes those spans, once the scope's review approves the identifier's exact binding; like a correction, it starts each span's next analysis generation (§12.3).
````

### 0.72.7 §9.7 window rule (F-D205-R2-01)

Was:

````text
   - **Windows** (both versions). The text to be cut is tokenized once, as a whole. The first window begins at its start. A window ends before the 257th token after its beginning; while the window's own text, tokenized alone, has more than 256 tokens, that end moves back by one token. The last window ends where the text ends. The next window begins at the 32nd token before the previous window's end, so consecutive windows share at least 32 tokens. A boundary that falls inside a character moves back to the start of that character. Each window begins after the one before it. This gives the served version's windows unchanged, except those after a moved-back end, where the implementation shared 31 tokens (found by the reference chunker, increment 16c-3); no deployed index holds any.

````

Now:

````text
   - **Windows** (both versions). The text to be cut is tokenized once, as a whole. Each token has the character where its source begins. The **boundaries** are those characters, each once, and the text's end; a window begins and ends at boundaries only, so no character is cut.
     1. The first window begins at the text's start.
     2. For a window that begins at `b`, count tokens from the first one whose source begins at or after `b`. Its end `e` is the latest boundary with at most 256 counted tokens before it. While the text from `b` to `e`, tokenized alone, has more than 256 tokens, `e` moves back by one boundary.
     3. If `e` is the text's end, the window is the last.
     4. Otherwise the next window begins at the latest boundary `b'` such that at least 32 tokens' sources begin from `b'` up to `e`, or at the first boundary after `b` if that is later.

     Token positions are always taken again from the boundary, never carried past it. For 300 `㌕` the first three windows are the characters `[0, 85)`, `[74, 159)` and `[148, 233)`. The implementation of increment 10b carried the token position, so it differs from this rule after a boundary inside a character and after an end that moved back. No deployed index holds such windows.

````

### 0.72.8 §12.3 generations (F-D205-R2-02)

Was:

````text
Each correction gives the span the next **analysis generation**, counted from 0 at capture, and every posting and extracted entry records the generation it was made under. The barrier below rejects that span's entries of an older generation, and the span is analyzed again under the new tag; entries of other spans, and vectors, which do not depend on the tag, stay. 
````

Now:

````text
Every change of a span's tag, by a correction or by deferred detection (§8.3), starts the span's next **analysis generation**, counted from 0 at capture. A job records each span's generation when it reads the span, and every posting, extracted entry and dictionary it writes keeps that number through publication, merge and rebuild. A segment covers a span only at the span's current generation: entries of an older one are never served, and the span belongs to the delta (§9.3) until a segment holds its current analysis. Entries of other spans, and vectors, which do not depend on the tag, stay. 
````

### 0.72.9 §12.3 the barrier's scope (F-D205-R2-02)

Was:

````text
- The correction is a **barrier commit** (§13.2): UPMS-derived representations of the old revision (postings, embeddings, E2 rows, hub lines) are rejected by ancestry at once, and regenerated from the replacement.

````

Now:

````text
- The correction is a **barrier commit** (§13.2): for a replacement or a retraction, UPMS-derived representations of the old revision (postings, embeddings, E2 rows, hub lines) are rejected by ancestry at once, and regenerated from the replacement; for a language tag, only the span's entries of older generations are.

````
