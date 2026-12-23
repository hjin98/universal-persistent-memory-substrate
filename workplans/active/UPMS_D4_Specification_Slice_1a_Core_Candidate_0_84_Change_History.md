# UPMS D4 Specification, Change Map (Candidate 0.83 → 0.84)

22 December 2026 · written by Claude (AI, Opus 5.6) · change history, not authority

Revision 0.84 answers the outside review of 0.83. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_83.md` | `7336c6f4176336c451736ed0ca28d3214b9bd84d960b70df35700fb2d68982b9` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_84.md` | `7a6a0862a1764eadd296fa198662e15fe9d9bf5fd09e83733c2e47746feea520` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-083-01, F-083-02 | §10.5, Release: one rule for every answer that rests on the counts |
| F-083-03 to -05 | Evidence 1.86, Q4-8 |
| References | Front matter |

## Edits

### 0.84.1 title

Was:

````text
Slice 1a-core, Candidate 0.83

````

Now:

````text
Slice 1a-core, Candidate 0.84

````

### 0.84.2 revision 0.84

Was:

````text
It is bound with core 6.34, the retrieval annex 6.32, D2 1.18 and evidence candidate 1.85. Change maps:
````

Now:

````text
**Revision 0.84** answers the outside review of 0.83 (`UPMS_D4_0_83_Evidence_1_85_Independent_4_Sol_Review.md`, F-083-01, -02): §10.5 has one release rule for every `search` answer, whatever it carries. It is bound with core 6.34, the retrieval annex 6.32, D2 1.18 and evidence candidate 1.86. Change maps:
````

### 0.84.3 change maps

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_83_Change_History.md`;
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_84_Change_History.md`;
````

### 0.84.4 author

Was:

````text
revisions 0.80 to 0.83 by Claude (AI, Opus 5.6)
````

Now:

````text
revisions 0.80 to 0.84 by Claude (AI, Opus 5.6)
````

### 0.84.5 parents

Was:

````text
**For revisions 0.75 to 0.83:**
````

Now:

````text
**For revisions 0.75 to 0.84:**
````

### 0.84.6 parents, D1 reading

Was:

````text
**For revisions 0.80 to 0.83:** the reading
````

Now:

````text
**For revisions 0.80 to 0.84:** the reading
````

### 0.84.7 bound with

Was:

````text
Candidate_1_85.md` (the acceptance evidence)
````

Now:

````text
Candidate_1_86.md` (the acceptance evidence)
````

### 0.84.8 §10.5, Release

Was:

````text
  - **Release.** The release record holds every span named in the JSON or in the text, but no span that is only counted; an answer that names a span has a release record even when it has no item. The counts make the answer depend on every scope of the `effective_scope`, not only on those of its items:
    - its release right covers all those scopes;
    - the transaction that commits its release record checks that the caller's `read` and the barrier epoch of each of them are those of the evaluation. If one changed, the answer is built again under a fresh right, within the builds that §22 allows, and a continuation can then be refused as §10.3 states;
    - an envelope-only answer, such as a recovery whose estimate or offered call was sized from a page with these counts, gets the same check in the transaction that commits its size-only entry (§13.1). It carries no memory content, so no right follows it after that;
    - after the commit, a barrier on any of those scopes fences the right (§13.2), also when it concerns only a span that was counted and not named;
````

Now:

````text
  - **Release.** The release record holds every span named in the JSON or in the text, but no span that is only counted; an answer that names a span has a release record even when it has no item. The counts make every answer that rests on this evaluation depend on every scope of the `effective_scope`, not only on those of its items. This holds for a page with items, a page with neither item nor name, and an envelope-only answer, whose estimate or offered call was sized from a page with these counts. One rule covers them all:
    - the answer's release right covers all those scopes until it is sent (§13.2). Where the answer commits a size-only entry (§13.1), that commit takes the place of the release-record commit in §13.2;
    - the transaction of that commit checks that the caller's `read` and the barrier epoch of each of those scopes are those of the evaluation. If one changed, the answer is built again under a fresh right, within the builds that §22 allows, and a continuation can then be refused as §10.3 states;
    - after the commit, a barrier on any of those scopes fences the right, also when it concerns only a span that was counted and not named;
````
