# UPMS D4 Specification, Change Map (Candidate 0.82 → 0.83)

22 December 2026 · written by Claude (AI, Opus 5.6) · change history, not authority

Revision 0.83 answers the outside review of 0.82. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_82.md` | `5e1a77c2049806f0e205f5001c1a605958f191e121d510344c3ba415004117a9` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_83.md` | `7336c6f4176336c451736ed0ca28d3214b9bd84d960b70df35700fb2d68982b9` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-082-01 | §10.5, Release: the scopes counted, at the commit, for a recovery and after the commit |
| F-082-02 | §10.5, embedding, and R-46: a scope whose configuration allows no embedding |
| F-082-03 to -06 | Evidence 1.85, Q4-7 and Q4-8 |
| References | Front matter |

## Edits

### 0.83.1 title

Was:

````text
Slice 1a-core, Candidate 0.82

````

Now:

````text
Slice 1a-core, Candidate 0.83

````

### 0.83.2 revision 0.83

Was:

````text
It is bound with core 6.34, the retrieval annex 6.32, D2 1.18 and evidence candidate 1.84. Change maps:
````

Now:

````text
**Revision 0.83** answers the outside review of 0.82 (`UPMS_D4_0_82_Evidence_1_84_Independent_3_Sol_Review.md`, F-082-01, -02): §10.5 binds every answer that rests on the counts, a recovery included, to the scopes they were counted over, and states where a scope's configuration allows no embedding. It is bound with core 6.34, the retrieval annex 6.32, D2 1.18 and evidence candidate 1.85. Change maps:
````

### 0.83.3 change maps

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_82_Change_History.md`;
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_83_Change_History.md`;
````

### 0.83.4 author

Was:

````text
revisions 0.80 to 0.82 by Claude (AI, Opus 5.6)
````

Now:

````text
revisions 0.80 to 0.83 by Claude (AI, Opus 5.6)
````

### 0.83.5 parents

Was:

````text
**For revisions 0.75 to 0.82:**
````

Now:

````text
**For revisions 0.75 to 0.83:**
````

### 0.83.6 parents, D1 reading

Was:

````text
**For revisions 0.80 to 0.82:** the reading
````

Now:

````text
**For revisions 0.80 to 0.83:** the reading
````

### 0.83.7 bound with

Was:

````text
Candidate_1_84.md` (the acceptance evidence)
````

Now:

````text
Candidate_1_85.md` (the acceptance evidence)
````

### 0.83.8 §10.5, embedding

Was:

````text
  - **embedding**: the spans, of original text or of a rendering, with some byte in a chunk of the served embedding version whose vector is not published, whatever the state or outcome of its job.
````

Now:

````text
  - **embedding**: the spans, of original text or of a rendering, with some byte in a chunk of the served embedding version whose vector is not published, whatever the state or outcome of its job. Where the scope's `eligible_processors` do not hold the embedding processor, they still count, and the scope's entry and the text line state the reason `processor_ineligible`, so that a reader does not take them for work under way.
````

### 0.83.9 §10.5, Release

Was:

````text
  - **Release.** The release record holds every span named in the JSON or in the text, but no span that is only counted; an answer that names a span has a release record even when it has no item. The counts are released with the answer: where the caller's `read` in a scope counted, or that scope's barrier epoch, changed after the evaluation, the answer is assembled again before its release, although no span that is only counted is a released item (§§13.1, 13.2, core §8.2);
````

Now:

````text
  - **Release.** The release record holds every span named in the JSON or in the text, but no span that is only counted; an answer that names a span has a release record even when it has no item. The counts make the answer depend on every scope of the `effective_scope`, not only on those of its items:
    - its release right covers all those scopes;
    - the transaction that commits its release record checks that the caller's `read` and the barrier epoch of each of them are those of the evaluation. If one changed, the answer is built again under a fresh right, within the builds that §22 allows, and a continuation can then be refused as §10.3 states;
    - an envelope-only answer, such as a recovery whose estimate or offered call was sized from a page with these counts, gets the same check in the transaction that commits its size-only entry (§13.1). It carries no memory content, so no right follows it after that;
    - after the commit, a barrier on any of those scopes fences the right (§13.2), also when it concerns only a span that was counted and not named;
````

### 0.83.10 §24 reading R-46

Was:

````text
The author found no way in this slice for a span that a reader may read to be excluded for good: the chunker windows every long input (§9.7), and a record that no processor may receive carries a restriction tag, which this slice gives no semantics, so that every reader is denied (§§7.1, 9.2). A later slice that changes either would make the embedding age grow without end, and would need the count apart.
````

Now:

````text
The embedding number and age measure text without a vector, not work that can progress: they grow for as long as a scope's configuration allows no embedding (§5.2), and the stated reason tells the two apart. No other lasting exclusion of a readable span was found: long input is windowed (§9.7), and a restriction tag denies every reader too (§§7.1, 9.2).
````
