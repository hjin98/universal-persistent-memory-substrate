# UPMS D4 Specification, Change Map (Candidate 0.70 → 0.71)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.71 repairs Astra's independent review of the D-205 package (`UPMS_D205_Package_Independent_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_70.md` | `afdc8708e41370e589e904dde298bd64267a7bf354125bcb79fac2e404db058a` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_71.md` | `b97ff525aef699d0a947de2197989f41a2f30ffe729b9c190df1eb8b6936d798` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D205-01 (with core 6.32) | §12.1: the exception is bounded to one human user |
| SC-D205-02 | §9.2, R-43: the vector and inference copies are not retained; the plan and committed labels are. **For the owner:** narrower than B16's "never retained" |
| F-D205-01 | §12.3, §14.1: the correction's span, tag and generation are replayable |
| F-D205-05 | §12.3, §16: a correction with a replacement is refused whole at quota |
| F-D205-06 | §2, §5.1, R-42 |
| F-D205-07 | §9.7: one window rule; complete heading lines |
| F-D205-02 to -04 | Evidence 1.73 |

## Edits

### 0.71.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.70

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.71

````

### 0.71.2 kind: revision 0.71

Was:

````text
It is bound with core candidate 6.31, retrieval annex candidate 6.31, D2 candidate 1.15 and evidence candidate 1.72. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_70_Change_History.md`;
````

Now:

````text
**Revision 0.71** repairs Astra's independent review of the package (`UPMS_D205_Package_Independent_Astra_Review.md`, NO-PASS for D4 0.70): SC-D205-02, F-D205-01 and F-D205-05 to -07. It is bound with core candidate 6.32, retrieval annex candidate 6.32, D2 candidate 1.15 and evidence candidate 1.73. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_71_Change_History.md`;
````

### 0.71.3 parents

Was:

````text
**For revision 0.70:** D-205, core candidate 6.31 with retrieval annex candidate 6.31, and D2 candidate 1.15;
````

Now:

````text
**For revisions 0.70 and 0.71:** D-205, core candidate 6.32 with retrieval annex candidate 6.32 (6.31 for 0.70), and D2 candidate 1.15;
````

### 0.71.4 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_72.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_73.md` (the acceptance evidence)
````

### 0.71.5 §2 delta (F-D205-06)

Was:

````text
The eligible spans that no published segment of the plan's own version covers,
````

Now:

````text
The eligible spans that no segment covers of those the plan uses (published, and of the plan's own version),
````

### 0.71.6 §5.1 times (F-D205-06)

Was:

````text
No record kind of this slice states a valid time or an occurrence time, so none is stored, filtered on or derived here; they arrive with the kinds that state them (D-205 A7, reading R-42).
````

Now:

````text
No record kind of this slice states a valid time, so none is stored, filtered on or derived here (D-205 A7, reading R-42). An event's `stated_occurrence_time` is always `null`, since no capture operation of this slice takes one. Both arrive with the kinds and operations that state them.
````

### 0.71.7 §5.1 token scope set (F-D205-06)

Was:

````text
rejected if presented by another principal or after 24 h (core §10.3, §10.1).
````

Now:

````text
rejected if presented by another principal or after 24 h (core §10.3, §10.1). The scope set records what the value was computed over. It is not compared when the token is used, since every read evaluates the caller's rights again (D-205 B24).
````

### 0.71.8 §9.2 request content (SC-D205-02)

Was:

````text
The input and its vector are not retained after the request, and what the request returns is released or withheld under the ordinary rules (D-205 B16, reading R-43).
````

Now:

````text
The vector, and any copy of the text made to compute it, are not retained after the request. What the request records anyway keeps its ordinary protection and lifecycle: the plan with its query text (§5.2, R3), a recorded key offer (§12.1), and a label the caller then commits. What the request returns is released or withheld under the ordinary rules (D-205 B16, reading R-43).
````

### 0.71.9 §9.7 headings (F-D205-07)

Was:

````text
and a heading may be underlined. Text of white space only that follows a region belongs to that region and never forms one.
````

Now:

````text
and a heading may be underlined. A **heading line** is then the heading's complete source lines, its underline and every line of its text included: they begin the region, and no chunk boundary falls inside them unless the heading alone exceeds the maximum. Text of white space only belongs to the region before it, or to the first region when none is before it, and never forms a region.
````

### 0.71.10 §9.7 version 1 windows (F-D205-07)

Was:

````text
| Chunker | Windows of at most 256 tokens, within one span, overlapping by the fewest whole characters that cover at least 32 tokens | Chunker 2 (item 3) |
````

Now:

````text
| Chunker | Windows (item 3) over the text of one span | Chunker 2 (item 3) |
````

### 0.71.11 §9.7 window rule (F-D205-07)

Was:

````text
a single sentence or line above the maximum is cut into windows of at most 256 tokens overlapping by the fewest whole characters that cover at least 32 tokens, the only overlap. No cut falls inside a character.
````

Now:

````text
a single sentence or line above the maximum is cut into windows, the only overlap.
   - **Windows** (both versions). The text to be cut is tokenized once, as a whole. The first window begins at its start. A window ends before the 257th token after its beginning; while the window's own text, tokenized alone, has more than 256 tokens, that end moves back by one token. The last window ends where the text ends. The next window begins at the 32nd token before the previous window's end, so consecutive windows share at least 32 tokens. A boundary that falls inside a character moves back to the start of that character. Each window begins after the one before it. This gives the served version's windows unchanged, except those after a moved-back end, where the implementation shared 31 tokens (found by the reference chunker, increment 16c-3); no deployed index holds any.
````

### 0.71.12 §12.1 hidden keys (SC-D205-01)

Was:

````text
This slice accepts that: the refusal discloses
````

Now:

````text
This slice accepts that, since its one human user's sessions learn only of that user's own hidden keys; a slice with several principals needs its own ruling. The refusal discloses
````

### 0.71.13 §12.1 hidden keys: core

Was:

````text
(core candidate 6.31 §5.4; D-205 A10)
````

Now:

````text
(core candidate 6.32 §5.4; D-205 A10)
````

### 0.71.14 §9.2 tags: core

Was:

````text
(core candidate 6.31 §7.4; D-205 A8)
````

Now:

````text
(core candidate 6.32 §7.4; D-205 A8)
````

### 0.71.15 §12.3 language tag: generations and replay (F-D205-01)

Was:

````text
The span's postings and extracted entries under the old tag are rejected by the barrier below, and the span is analyzed again under the new tag. Detection never replaces a corrected tag.
````

Now:

````text
Each correction gives the span the next **analysis generation**, counted from 0 at capture, and every posting and extracted entry records the generation it was made under. The barrier below rejects that span's entries of an older generation, and the span is analyzed again under the new tag; entries of other spans, and vectors, which do not depend on the tag, stay. The latest correction by log position holds. Detection never replaces a corrected tag.
````

### 0.71.16 §12.3 a correction at quota (F-D205-05)

Was:

````text
- History shows the old revision paired with its correction; correction never claims erasure (core §6.3).
````

Now:

````text
- At the scope quota, a correction with a replacement is refused with `quota_exceeded` before anything is logged or withheld (§16). A retraction or a redaction still withholds the wrong text at once, and the replacement can be added when there is room.
- History shows the old revision paired with its correction; correction never claims erasure (core §6.3).
````

### 0.71.17 §14.1 correction replay (F-D205-01)

Was:

````text
| `correction` | Target revision identity, `replacement` or `retraction`, replacement revision identity if any |
````

Now:

````text
| `correction` | Target revision identity; `replacement`, `retraction` or `language_tag`; the replacement's revision identity if any; for a language tag, the span's number, the new tag and the analysis generation it starts |
````

### 0.71.18 §14.1 what an entry may carry (F-D205-01)

Was:

````text
and only identities, kinds, times, reason classes and access metadata, never payload (core §12.4):
````

Now:

````text
and only identities, kinds, times, reason classes, language and restriction tags, and access metadata, never payload (core §12.4):
````

### 0.71.19 §16 quota (F-D205-05)

Was:

````text
A barrier (a correction's or redaction's withholding, a retraction, a suppression, a deletion) proceeds at quota. Text a correction adds in its replacement counts against the quota |
````

Now:

````text
An operation that adds no text (a retraction, a redaction, a suppression, a deletion, a language-tag correction) proceeds at quota. A correction with a replacement adds text, so it is admitted whole or refused whole |
````

### 0.71.20 R-42 (F-D205-06)

Was:

````text
binds a kind that states them; this slice's kinds state only observed time |
````

Now:

````text
binds a kind or operation that states them; this slice's capture states only observed time |
````

### 0.71.21 R-43 (SC-D205-02)

Was:

````text
a request's own text may be embedded for that request alone | SC-I10B-02, D-205 B16: a label offered before commit, and a query, are no revision that a manifest could name | A request text that is retained |
````

Now:

````text
a request's own text may be embedded for that request alone, and the vector is not kept. The plan keeps its query text | SC-I10B-02, D-205 B16: a label offered before commit, and a query, are no revision that a manifest could name. The register's "never retained" cannot mean the plan's query text, which annex R3 requires (SC-D205-02) | A retained vector or inference copy of request text |
````
