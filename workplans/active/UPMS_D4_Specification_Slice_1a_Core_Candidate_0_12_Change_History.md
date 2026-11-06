# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.11 → 0.12)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.11, the edits give 0.12 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_11.md` | `a81a7fe8d853778c5e415edd18325a7bd3d7b2cc9c2bcbc084322501f50bd6b2` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_12.md` | `65f480342b1ea0291b39c5766265e629827445b1b592b3dd3d353e082bb42076` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-74 | `get_context` layers include the retrieval component; the 25%/75% split applies at either layer | §10.8 |
| F-G0-75 | The fallback stated by the layer order | §10.8 |
| F-G0-76 | A size-only entry that cannot commit yields `release_unavailable`, outcome unchanged | §13.1 |
| Editorial | Companions | Header |

## Edits

### E4.12.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.11
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.12
````

### E4.12.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_11_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Revision 0.12 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component is layered (F-G0-74), the layer fallback is stated by order, and a failed size-only accounting entry is handled like a failed release record (F-G0-76). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_12_Change_History.md`.
````

### E4.12.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_12.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_8.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_13.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_9.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

### E4.12.4 get_context split at either layer

Was:

````text
| `get_context{task_ref?, max_content?}` | The L0 hub and the task's latest checkpoint fill 25% of the response's content bound (§10.10), retrieval 75%, unused share reusable. Content that does not fit is listed as omitted with a continuation; nothing is silently dropped (O3; §24 reading R-9) |
````

Now:

````text
| `get_context{task_ref?, max_content?}` | The L0 hub and the task's latest checkpoint fill 25% of the response's content bound (§10.10), retrieval 75%, unused share reusable, at whichever layer is served (Layers, below). Content that does not fit is listed as omitted with a continuation; nothing is silently dropped (O3; §24 reading R-9) |
````

### E4.12.5 get_context layers with retrieval (F-G0-74)

Was:

````text
| `get_context` | Hub line titles with handles; the checkpoint's section headings | Hub lines and checkpoint text |
````

Now:

````text
| `get_context` | Hub line titles with handles; the checkpoint's section headings; retrieval hits as `search` `index` items | Hub lines and checkpoint text; retrieval hits as excerpts, each span with its surrounding text |
````

### E4.12.6 fallback by order (F-G0-75)

Was:

````text
A layer a read does not serve is answered with the nearest smaller layer it serves, or the smallest if none is smaller, and the envelope states the layer served.
````

Now:

````text
Layers are ordered `index` < `excerpt` < `full`. A layer a read does not serve is answered with the largest layer it serves that is smaller than the one requested, or, if it serves none smaller, with the smallest layer it serves; the envelope states the layer served. In `get_context` the layer sets the projection of each component, and the 25%/75% split applies at either layer.
````

### E4.12.7 size-only entry failure (F-G0-76)

Was:

````text
before it is handed to the send owner, so that the release accounting of §10.10 covers every result.
````

Now:

````text
before it is handed to the send owner, so that the release accounting of §10.10 covers every result. If that entry cannot commit, the caller gets `release_unavailable` and nothing else, and the operation's recorded outcome and result record are unchanged, so a retry returns the result (§6.2).
````
