# UPMS Evidence Specification, Change Map (Candidate 1.55 → 1.56)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.56 binds the evidence to D4 0.54 and D2 candidate 1.14, and repairs F-I11AR4-03 of Astra's independent round four (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_4_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to 1.55, the edits give 1.56 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55.md` | `291af3e94eec8a764ad8358888e81d8bfb92fc97eea1ca9ecfdabfd65729584a` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_56.md` | `2c6963fe6cb05f79a88c636512fbba60c03cd79a215e85c26d8e5477063c89e5` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-I11AR4-03 (1) no class fits | C-10.10-15 is partial: unreachable through a session at the index layer |
| F-I11AR4-03 (2) oversized group | Case Q3-7; rows C-10.3-16, C-10.3-17 |
| F-I11AR4-03 (3) P52-11's remaining clauses | Q3-5's 5 ms and token trajectories (C-10.3-18, -19); Q3-4's first-cursor window (C-16-22) |
| F-I11AR4-03 Q3-1's oracle | Planted markers no request field contains |
| F-I11AR4-01, -02 (evidence side) | Q3-2 and Q3-3 under named tasks (C-10.3-20); the escalation's follow-through needs §20's approval command, so C-10.10-15 is partial |
| F-I11AR4-04 (evidence side) | Q3-1's empty-answer and refusal trajectories (C-10.10-19) |
| P52-2's residual | CM-1 and C-10.10-2 state the structure part |

## Edits

### 1.56.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.55

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.56

````

### 1.56.2 kind: revision 1.56

Was:

````text
Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55_Change_History.md`.
````

Now:

````text
**Revision 1.56** is bound with D4 0.54 and D2 candidate 1.14. It repairs F-I11AR4-03 of Astra's independent round four (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_4_Astra_Review.md`):
- the oversized key group gains case Q3-7;
- task context through every next call, the 5 ms rule, inference tokens and the shrunk first-cursor window gain trajectories and rows;
- branches no session can reach, or that need §20's approval command, are marked partial;
- Q3-1's structure oracle uses planted markers;
- CM-1 and C-10.10-2 state the structure part.

Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_56_Change_History.md`; for 1.55, read `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55_Change_History_Corrected.md`, which replays byte for byte (F-I11AR4-05).
````

### 1.56.3 author

Was:

````text
Revision 1.55 was written under the owner's delegation of regular decisions (D-147), without subagents.
````

Now:

````text
Revisions 1.55 and 1.56 were written under the owner's delegation of regular decisions (D-147), without subagents.
````

### 1.56.4 parents

Was:

````text
for revision 1.55, core candidate 6.30 and D2 candidate 1.13 in place of 1.12 (not yet ratified).
````

Now:

````text
for revision 1.55, core candidate 6.30 and D2 candidate 1.13 in place of 1.12 (not yet ratified); for revision 1.56, D2 candidate 1.14 in place of 1.13.
````

### 1.56.5 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_54.md` ("D4 §n")
````

### 1.56.6 CM-1 parts

Was:

````text
Each response is content plus envelope;
````

Now:

````text
Each response is an envelope, with content when it returns memory and, for `search`, a structure part;
````

### 1.56.7 C-10.10-2

Was:

````text
| C-10.10-2 | Every agent-facing result, reads, content-bearing mutations and write acknowledgements, has content and a control envelope | CM-1, T17 | covered | D4 0.10 |
````

Now:

````text
| C-10.10-2 | Every agent-facing result, reads, content-bearing mutations and write acknowledgements, has a control envelope, with content when it returns memory and, for a `search` answer, a structure part (core candidate 6.30 §10.4.2 item 2) | CM-1, T17, Q3-1 | covered | D4 0.10; changed for D4 0.54 |
````

### 1.56.8 Q3-1 marker oracle

Was:

````text
with the excerpts removed from both texts, no substring of 12 or more characters of any released record's body remains (the structure carries no memory text);
````

Now:

````text
every released record's body carries a planted marker that no query, plan or other request field contains, and with the excerpts removed from both texts no marker remains (the structure carries no memory text); an answer with no item still names both content parts; a refused new search carries no structure fields;
````

### 1.56.9 Q3-2 task context

Was:

````text
a re-issue after the first window's items were released | The envelope alone,
````

Now:

````text
a re-issue after the first window's items were released; every trajectory under a named `task_ref`, and also with the allowance short of the page while `max_content`, or the class's structure limit, also keeps it out | Every offered call carries the request's `task_ref`, and the release records of a call and its follow-up name the same task; a page the allowance cannot hold is the owner's escalation whatever else keeps it out, with an `approval_ref` the owner approves by `upms approve` (§20), and following the approval releases it. The envelope alone,
````

### 1.56.10 Q3-2 mutants

Was:

````text
Ignore the structure in the recovery; carry `max_content` into the same-class call;
````

Now:

````text
Ignore the structure in the recovery; drop `task_ref` from an offered call; judge the allowance after the other bounds; carry `max_content` into the same-class call;
````

### 1.56.11 Q3-3 task context

Was:

````text
the last page at orientation offers one re-issue at recall and at recall one at explanation, each from the first window;
````

Now:

````text
the last page at orientation offers one re-issue at recall and at recall one at explanation, each from the first window and with the request's `task_ref`;
````

### 1.56.12 Q3-4

Was:

````text
| Q3-4 FIRSTWIN-1 | D4 §16 (candidate cap) | A search with similarity hits that spans three windows: with the first window evaluated, with its query vector cut by the cap, and with its A tier partly read | No window past the first cursor serves a proposal, and each states `first_window_only`, `first_window_unevaluated` or `first_window_partial`, as the first window's evaluation was; no exact item of any window is proposed | Serve proposals past the first cursor; state `first_window_only` after an unevaluated or partial first window |
````

Now:

````text
| Q3-4 FIRSTWIN-1 | D4 §16 (candidate cap) | A search with similarity hits that spans three windows: with the first window evaluated, with its query vector cut by the cap, and with its A tier partly read; a first window whose proposals the cap cut, followed by a smaller window still at the first cursor | No window past the first cursor serves a proposal, and each states `first_window_only`, `first_window_unevaluated` or `first_window_partial`, as the first window's evaluation was; no exact item of any window is proposed; the smaller first-cursor window serves the cut proposals once | Serve proposals past the first cursor; state `first_window_only` after an unevaluated or partial first window; drop the first-cursor window's proposals |
````

### 1.56.13 Q3-5 timing and tokens

Was:

````text
inspect the process for a query-vector cache | The first window's
````

Now:

````text
an inference that times out within 5 ms of the deadline and one that fails 50 ms before it; a window whose inference never starts; inspect the process for a query-vector cache | The first of the two failures is the cap's `work_budget` stop and the second a model error; a window whose inference never started counts no internal tokens; the first window's
````

### 1.56.14 §4.14 Q3-7

Was:

````text

| Q3-6 KEYUNAVAIL-1 |
````

Now:

````text

| Q3-7 GROUPCUT-1 | D4 §10.3 step 9, §24 R-35 | A source with 200 author renderings that all match the query, so that one key group holds 201 candidates, searched at recall; then the same with one rendering that matches only in copied text | The first window releases at most the cap, names the cut, and continues inside the group; the next window releases the rest without the source, the copied-text rendering labeled `rendering_insertion` without ranges; no candidate is released twice or skipped | Cut at the group's start; release the whole group past the cap; resume after the group |
| Q3-6 KEYUNAVAIL-1 |
````

### 1.56.15 coverage §10.1–10.3

Was:

````text
TOPK-1, Q3-2, Q3-3, Q3-5, Q3-6 |
````

Now:

````text
TOPK-1, Q3-2, Q3-3, Q3-5, Q3-6, Q3-7 |
````

### 1.56.16 C-10.3-16

Was:

````text
| C-10.3-16 | Candidate windows, cursors, blocks and key groups as §10.3 step 9 defines them | Q3-3, Q3-4 | covered | D4 0.53 |
````

Now:

````text
| C-10.3-16 | Candidate windows, cursors, blocks and key groups as §10.3 step 9 defines them | Q3-3, Q3-4, Q3-7 | covered | D4 0.53; Q3-7 for D4 0.54 |
````

### 1.56.17 C-10.3-17 to -20

Was:

````text
| C-10.3-16 | Candidate windows, cursors, blocks and key groups as §10.3 step 9 defines them | Q3-3, Q3-4, Q3-7 | covered | D4 0.53; Q3-7 for D4 0.54 |

````

Now:

````text
| C-10.3-16 | Candidate windows, cursors, blocks and key groups as §10.3 step 9 defines them | Q3-3, Q3-4, Q3-7 | covered | D4 0.53; Q3-7 for D4 0.54 |
| C-10.3-17 | A key group with more candidates than the cap is cut inside it and continued inside it; its later renderings are decided without their source | Q3-7 | covered | D4 0.54 (R-35) |
| C-10.3-18 | Only an inference timeout within 5 ms of the deadline counts as the cap's stop | Q3-5 | covered | D4 0.54 (R-27) |
| C-10.3-19 | Internal tokens are counted only for an inference that started | Q3-5 | covered | D4 0.54 (R-27) |
| C-10.3-20 | Every next call a `search` answer offers carries the request's `task_ref` | Q3-2, Q3-3 | covered | D4 0.54 |

````

### 1.56.18 C-10.10-15

Was:

````text
| C-10.10-15 | No `search` item fits: the envelope alone with one executable re-issue by `plan_ref` stating the page's `C_ref` and `G_ref`: at the smallest class whose limits hold the page when the class's own do not, none when no class does, at the same class without `max_content` when only `max_content` keeps it out, the owner's escalation when only the allowance does | Q3-2 | covered | D4 0.52; completed for D4 0.53 |
````

Now:

````text
| C-10.10-15 | No `search` item fits: the envelope alone with one executable call stating the page's `C_ref` and `G_ref`, the bounds judged together, the allowance first: the owner's escalation with an `approval_ref` when the allowance cannot hold the page; else a re-issue by `plan_ref` with the request's `task_ref`, at the smallest class whose limits hold the page when the class's own do not, none when no class does, at the same class without `max_content` when only `max_content` keeps it out | Q3-2 | partial | D4 0.52; completed for D4 0.54. Two branches are not yet discriminated: the escalation's `approval_ref` and its follow-through need §20's `upms approve` (increment 16), and "none when no class does" is unreachable through a session at the index layer with one scope |
````

### 1.56.19 C-10.10-19

Was:

````text
| C-10.10-18 | `max_content` bounds a `search` answer's memory text only | Q3-1 | covered | D4 0.53 |

````

Now:

````text
| C-10.10-18 | `max_content` bounds a `search` answer's memory text only | Q3-1 | covered | D4 0.53 |
| C-10.10-19 | `content_parts` names the content texts whenever any are sent; a refusal carries no structure fields | Q3-1 | covered | D4 0.54 |

````

### 1.56.20 C-16-22

Was:

````text
| C-16-21 | No window past the first cursor serves similarity proposals; each states the first window's similarity status | Q3-4 | covered | D4 0.52 |

````

Now:

````text
| C-16-21 | No window past the first cursor serves similarity proposals; each states the first window's similarity status | Q3-4 | covered | D4 0.52 |
| C-16-22 | A smaller window still at the first cursor serves the proposals the cap cut from the first window, once | Q3-4 | covered | D4 0.54 |

````

### 1.56.21 Appendix B counts

Was:

````text
Counts, computed from the rows below: covered 704, later-slice 3, not-testable 22, owner-blocked 3, partial 2, structural 31, total 765.
````

Now:

````text
Counts, computed from the rows below: covered 709, later-slice 3, not-testable 22, owner-blocked 3, partial 3, structural 31, total 771.
````
