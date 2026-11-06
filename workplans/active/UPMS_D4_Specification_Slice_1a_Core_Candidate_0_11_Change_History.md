# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.10 → 0.11)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.10, the edits give 0.11 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_10.md` | `480a238e2e6ad50a1f6c0771b6e3752acae0f6f2dddf9f738daa3df46145fd7d` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_11.md` | `a81a7fe8d853778c5e415edd18325a7bd3d7b2cc9c2bcbc084322501f50bd6b2` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-69 | Send-owner write bounded by content bound plus envelope bound | §13.2 |
| F-G0-70 | Layers and defaults for every content-returning read; unserved layers answered with the nearest smaller one | §10.8 |
| F-G0-71 | Responses without content commit a size-only accounting entry | §13.1 |
| F-G0-72 | D-123 surfaces built; companions | Header, §21 |

## Edits

### E4.11.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.10
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.11
````

### E4.11.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_10_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Revision 0.11 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send-owner write bound counts content and envelope (F-G0-69), every content-returning read has defined layers (F-G0-70), responses without content are accounted (F-G0-71), and the D-123 surfaces are built (F-G0-72). Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_11_Change_History.md`.
````

### E4.11.3 Bound with

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_11.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_7.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_12.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_8.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

### E4.11.4 §13.2 send bound (F-G0-69)

Was:

````text
(a tool result is at most the returned-context limit, written with a 1 s timeout, after which it exits)
````

Now:

````text
(a tool result is at most its content bound plus the envelope bound of §10.10, written with a 1 s timeout, after which it exits)
````

### E4.11.5 §10.8 layers for every read (F-G0-70)

Was:

````text
**Layers** (core §10.4.2 item 1). `search` and `discover` take `detail`, `index` by default: per item, its handle, a short exact excerpt around the match (at most 40 reference tokens, **initial default**), source class, attribution, status and why it matched, with the result's counts and coverage. `expand` serves `excerpt` and `full`; `get_evidence` serves `full`. No layer carries synthesis except where labeled (§10.5).
````

Now:

````text
**Layers** (core §10.4.2 item 1). Every read that can return content takes `detail`:

| Read | `index` | `excerpt` | `full` | Default |
| --- | --- | --- | --- | --- |
| `search`, `discover` | Per item: handle, a short exact excerpt around the match (at most 40 reference tokens, **initial default**), source class, attribution, status, why it matched; the result's counts and coverage | — | — | `index` |
| `expand` | — | The span with its surrounding text | The whole revision | `excerpt` |
| `get_evidence` | — | — | Source spans, renderings, declarations and ancestry edges | `full` |
| `get_context` | Hub line titles with handles; the checkpoint's section headings | Hub lines and checkpoint text | — | `excerpt` |
| `get_overview` | Line titles with handles, status and counts | The projected lines | — | `excerpt` |
| `get_history` | Every revision's identity, kind, time and control states, no text | Also each changed span, the old paired with the new | Whole revisions | `index` |
| `explain_access` | The decision and the entry that decided it | — | The whole evaluation, with the session grant and every entry considered | `index` |

A layer a read does not serve is answered with the nearest smaller layer it serves, or the smallest if none is smaller, and the envelope states the layer served. No layer carries synthesis except where labeled (§10.5).
````

### E4.11.6 §13.1 size-only accounting (F-G0-71)

Was:

````text
If the release record cannot commit, the caller gets `release_unavailable` and nothing else (core §13, T63).
````

Now:

````text
If the release record cannot commit, the caller gets `release_unavailable` and nothing else (core §13, T63). A response without memory content (an envelope-only response, a write acknowledgement) commits instead a **size-only accounting entry** with its `E_ref`, carrying no content, before it is handed to the send owner, so that the release accounting of §10.10 covers every result.
````

### E4.11.7 §21 D-123 decided (F-G0-72)

Was:

````text
They are built only once the owner decides the proposed D-123; until then the cases that need them (T13's restore line, the decision parts of CO1 and T55) are blocked on that decision, not passed.
````

Now:

````text
The owner accepted them in D-123 (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`); they are built, and the cases that need them (T13's restore line, the decision parts of CO1 and T55) run normally.
````
