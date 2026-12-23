# UPMS D4 Specification, Change Map (Candidate 0.84 → 0.85)

22 December 2026 · written by Claude (AI, Opus 5.6) · change history, not authority

Revision 0.85 answers the outside review of 0.84. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_84.md` | `7a6a0862a1764eadd296fa198662e15fe9d9bf5fd09e83733c2e47746feea520` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-084-01 to F-084-03 | §10.5, Release, and §13.1: every such answer commits a release record |
| F-084-04 | Evidence 1.87, Q4-8 |
| References | Front matter |

## Edits

### 0.85.1 title

Was:

````text
Slice 1a-core, Candidate 0.84

````

Now:

````text
Slice 1a-core, Candidate 0.85

````

### 0.85.2 revision 0.85

Was:

````text
It is bound with core 6.34, the retrieval annex 6.32, D2 1.18 and evidence candidate 1.86. Change maps:
````

Now:

````text
**Revision 0.85** answers the outside review of 0.84 (`UPMS_D4_0_84_Evidence_1_86_Independent_5_Sol_Review.md`, F-084-01 to -03): every `search` answer that rests on the eligible population commits a release record, so §13's check, charge, fence and audit cover it without a second path. It is bound with core 6.34, the retrieval annex 6.32, D2 1.18 and evidence candidate 1.87. Change maps:
````

### 0.85.3 change maps

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_84_Change_History.md`;
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85_Change_History.md`;
````

### 0.85.4 author

Was:

````text
revisions 0.80 to 0.84 by Claude (AI, Opus 5.6)
````

Now:

````text
revisions 0.80 to 0.85 by Claude (AI, Opus 5.6)
````

### 0.85.5 parents

Was:

````text
**For revisions 0.75 to 0.84:**
````

Now:

````text
**For revisions 0.75 to 0.85:**
````

### 0.85.6 parents, D1 reading

Was:

````text
**For revisions 0.80 to 0.84:** the reading
````

Now:

````text
**For revisions 0.80 to 0.85:** the reading
````

### 0.85.7 bound with

Was:

````text
Candidate_1_86.md` (the acceptance evidence)
````

Now:

````text
Candidate_1_87.md` (the acceptance evidence)
````

### 0.85.8 §10.5, Release

Was:

````text
  - **Release.** The release record holds every span named in the JSON or in the text, but no span that is only counted; an answer that names a span has a release record even when it has no item. The counts make every answer that rests on this evaluation depend on every scope of the `effective_scope`, not only on those of its items. This holds for a page with items, a page with neither item nor name, and an envelope-only answer, whose estimate or offered call was sized from a page with these counts. One rule covers them all:
    - the answer's release right covers all those scopes until it is sent (§13.2). Where the answer commits a size-only entry (§13.1), that commit takes the place of the release-record commit in §13.2;
    - the transaction of that commit checks that the caller's `read` and the barrier epoch of each of those scopes are those of the evaluation. If one changed, the answer is built again under a fresh right, within the builds that §22 allows, and a continuation can then be refused as §10.3 states;
    - after the commit, a barrier on any of those scopes fences the right, also when it concerns only a span that was counted and not named;
````

Now:

````text
  - **Release.** A `search` answer depends on every scope of the `effective_scope`, not only on those of its items: through these counts, and through any estimate made before them. So every `search` answer that states something of the eligible population, or was sized, chosen or estimated from it, commits a **release record** (§13.1), never a size-only entry. That covers a page with or without items or names, an envelope-only answer, and an answer that carries the estimate of §10.3 step 2, `escalation_required` included. A refusal that rests on the request alone is not covered.
    - The record holds every span named in the JSON or in the text, but no span that is only counted, so it can hold none. Its sizes and the task's draw-down commit with it (§10.10).
    - The answer's release right covers all those scopes until it is sent (§13.2).
    - The transaction that commits the record checks that the caller's `read` and the barrier epoch of each of those scopes, one whose number is unknown included, are those of the evaluation. If one changed, the answer is built again under a fresh right, within the builds that §22 allows, and a continuation can then be refused as §10.3 states.
    - After the commit, a barrier on any of those scopes fences the right, also when it concerns only a span that was counted and not named, and the record gets the `revoked` control of §13.2;
````

### 0.85.9 §13.1

Was:

````text
A response without memory content (an envelope-only response, a write acknowledgement) commits instead
````

Now:

````text
A response without memory content (an envelope-only response, a write acknowledgement), other than a `search` answer that §10.5 gives a release record, commits instead
````
