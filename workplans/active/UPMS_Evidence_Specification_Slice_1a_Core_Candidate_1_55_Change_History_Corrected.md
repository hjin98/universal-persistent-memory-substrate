# UPMS Evidence Specification, Change Map (Candidate 1.54 → 1.55)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.55 binds the evidence to D4 0.53, D2 candidate 1.13 and core candidate 6.30, and repairs P52-9 to P52-11 of `UPMS_D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md` (Claude, not independent). Each replaced passage is quoted verbatim; applied in order to 1.54, the edits give 1.55 byte for byte. It corrects F-I11AR4-05 of Astra's round four (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_4_Astra_Review.md`): the reviewed map `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55_Change_History.md` dropped boundary newlines from two quoted passages, so it did not replay byte for byte. That map stays unchanged as reviewed; this one quotes every passage exactly.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_54.md` | `a122cfa20d8e05e6d16e571288a1541bb30dcbc9c711dadb06e8c647b64fde55` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55.md` | `291af3e94eec8a764ad8358888e81d8bfb92fc97eea1ca9ecfdabfd65729584a` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| P52-9 | C-10.1-11 gains Q3-2's refusal; C-10.10-15 Q3-2's completed oracle; C-16-19 Q3-3's two-group trajectory; C-10.3-14's replay Q3-5's cut-window page; C-10.3-12 Q3-5's exact-first oracle |
| P52-10 | Q3-1's over-long excerpt is replaced by trajectories that can run; a memory-text-free structure oracle; CM-5 states `G_ref` by subtraction, as D4 defines it |
| P52-11 | R-31 gains row C-10.3-15 and case Q3-6 |
| P52-1 (evidence side) | T165 and PG-1 run by direct entry; PG-1 also checks the session's structure cut |

## Edits

### 1.55.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.54

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.55

````

### 1.55.2 kind: revision 1.55

Was:

````text
Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_54_Change_History.md`.
````

Now:

````text
**Revision 1.55** is bound with D4 0.53, D2 candidate 1.13 and core candidate 6.30. It repairs P52-9 to P52-11 of the Claude review `UPMS_D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md` (not independent): every new row has a discriminating case, Q3-1's impossible trajectory is replaced, `key_unavailable` gains case Q3-6, and pages of 30 run by direct entry.

Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55_Change_History.md`.
````

### 1.55.3 author

Was:

````text
recorded as D-186 to D-190, without subagents.
````

Now:

````text
recorded as D-186 to D-190, without subagents. Revision 1.55 was written under the owner's delegation of regular decisions (D-147), without subagents.
````

### 1.55.4 parents

Was:

````text
and D2 candidate 1.12 (not yet ratified).
````

Now:

````text
and D2 candidate 1.12 (not yet ratified); for revision 1.55, core candidate 6.30 and D2 candidate 1.13 in place of 1.12 (not yet ratified).
````

### 1.55.5 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53.md` ("D4 §n")
````

### 1.55.6 CM-5 G_ref

Was:

````text
and `G_ref` the rest of its two content texts; for every other result,
````

Now:

````text
and `G_ref` the re-tokenized size of its two content texts less that `C_ref`, as D4 §10.10 defines it; for every other result,
````

### 1.55.7 T165 direct entry

Was:

````text
| T165 | RT14, D4 §10.3 step 8 | A complete plan
````

Now:

````text
| T165 | RT14, D4 §10.3 step 8 | By direct entry, since through a session the structure limit cuts a 30-item page (D4 §10.3 step 8): a complete plan
````

### 1.55.8 PG-1 direct entry

Was:

````text
| PG-1 PAGE-1 | D4 §10.3 steps 4, 5, 8; §10.8 | A corpus
````

Now:

````text
| PG-1 PAGE-1 | D4 §10.3 steps 4, 5, 8; §10.8 | By direct entry, as for T165, and again through a session at recall, where the page is cut by its structure with a continuation and every item is reached by paging: a corpus
````

### 1.55.9 Q3-1

Was:

````text
| Q3-1 STRUCT-1 | D4 §10.10, §13.1, §22; D2 1.12 §2 | A one-item `upms_search` in the orientation class over F-MIX, with the pinned tokenizer; the same with an excerpt of more than 1,500 reference tokens; two searches under one `task_ref` | The first returns its item: `C_ref` equals the oracle's count of the excerpt's two copies, `G_ref` the rest, `G_ref` ≤ 2,500, and the release record and the envelope state both; the second is answered by a re-issue at recall; the second search's remaining allowance is the first's less `C_ref + G_ref` | Count the whole content as `C_ref`; leave `G_ref` unbounded; charge the allowance with `C_ref` only; leave `G_ref` out of the release record |
````

Now:

````text
| Q3-1 STRUCT-1 | D4 §10.5, §10.10, §13.1, §22; D2 1.13 §2; core 6.30 §10.4.2 | A one-item `upms_search` in the orientation class over F-MIX, with the pinned tokenizer; the same over two readable scopes; the same with `max_content: 10`; two searches under one `task_ref`; an envelope-only `search` and an envelope-only answer of each other read | The first returns its item: `C_ref` equals the oracle's count of the excerpt's two copies, `G_ref` the texts' count less `C_ref`, `G_ref` ≤ 2,500, and the release record and the envelope state both; with the excerpts removed from both texts, no substring of 12 or more characters of any released record's body remains (the structure carries no memory text); over two scopes the envelope's `structure_limit` is 3,100; with `max_content: 10` the item is served when its memory text fits, though `G_ref` far exceeds 10; the second search's remaining allowance is the first's less `C_ref + G_ref`; every read of records (all but `explain_access`) states `scope_note` in its envelope, and every `search` envelope states `structure_ref` and `structure_limit` | Count the whole content as `C_ref`; leave `G_ref` unbounded; drop the per-scope term; charge the allowance with `C_ref` only; leave `G_ref` out of the release record; omit `scope_note` from envelope-only answers |
````

### 1.55.10 Q3-2

Was:

````text
| Q3-2 REISSUE-1 | D4 §10.1, §10.10 | A page none of whose items fits: with the class's structure limit below the page's structure; with `max_content` below its memory text; with the task allowance nearly spent; a re-issue with `query_text`; a `plan_ref` of another session | The envelope alone, `budget_limited`, with one next call: `upms_search{plan_ref, page_size: 1}`, naming the smallest class whose limits hold the page in the first case, none in the second, the owner's escalation in the third; following it returns the item with `reissue_of` recorded; the last two are refused with `plan_invalid{reason: plan_ref}` | Ignore the structure in the recovery; accept any argument on a re-issue |
````

Now:

````text
| Q3-2 REISSUE-1 | D4 §10.1, §10.10 | A page none of whose items fits: with the class's structure limit below the page's structure; with `max_content` below its memory text; with the task allowance between the page's `C_ref` and its `C_ref + G_ref`; a re-issue with `query_text`; a `plan_ref` of another session; a new search without `query_text`; a re-issue after the first window's items were released | The envelope alone, `budget_limited`, with one next call stating `estimated_content_ref` and `estimated_structure_ref`: `upms_search{plan_ref, page_size: 1}` naming the smallest class whose limits hold the page in the first case; the same at the same class without `max_content` in the second; the owner's escalation in the third; following each returns the item with `reissue_of` recorded; the fourth and fifth are refused with `plan_invalid{reason: plan_ref}`, the sixth with `plan_invalid{reason: query_text}`; the last re-releases the first window's items and draws them from the allowance again | Ignore the structure in the recovery; carry `max_content` into the same-class call; accept any argument on a re-issue; accept a new search without `query_text` |
````

### 1.55.11 Q3-3

Was:

````text
| Q3-3 TERMINAL-1 | D4 §16 (work budget) | A search whose window's fixed work exhausts the engine cap before its first block, in each class; one whose first block is one group that the cap stops | Each answer keeps what it checked, is `budget_limited` and has no continuation token; orientation offers one re-issue at recall and recall one at explanation, each from the first window; explanation and decision basis offer none | Offer no re-issue; escalate to a class of the same cap |
````

Now:

````text
| Q3-3 TERMINAL-1 | D4 §10.3 step 9, §16 (candidate cap, work budget) | A search whose window's fixed work exhausts the engine cap before its first block, in each class, once with candidates ordered and once with none; one whose first block is one key group that the cap stops, with more items than a page holds; one whose first block holds two key groups and the cap stops inside it | The terminal answers keep what they checked, name what they kept and trimmed, are `budget_limited` and have no window continuation; their pages before the last carry page continuations and no re-issue; the last page at orientation offers one re-issue at recall and at recall one at explanation, each from the first window; explanation and decision basis offer none. The two-group stop continues at the same cursor with a first block of one key group, and the chain releases every item once | Offer no re-issue; offer it on every page; escalate to a class of the same cap; leave the fixed-work stop with nothing ordered without a re-issue; halve a one-group block |
````

### 1.55.12 Q3-5

Was:

````text
| Q3-5 INFER-CAP-1 | D4 §10.3 step 7, §10.9 | A search whose exact work leaves less of the engine cap than the inference needs; a page of a window whose vector was served, under a slowed inference; inspect the process for a query-vector cache | The inference stops at the cap as a `work_budget` stop of the similarity route; the page is refused with `search_projection_changed`; no query vector outlives its request | Give the inference its own cap; cache query vectors |
````

Now:

````text
| Q3-5 INFER-CAP-1 | D4 §10.3 step 7, §10.9 | A search whose exact work leaves less of the engine cap than the inference needs; a page of a window whose vector was served, under a slowed inference; a page of a window whose vector the cap cut; inspect the process for a query-vector cache | The first window's exact items are all decided (its exact total is not lowered by the inference) while the inference stops at the cap as a `work_budget` stop of the similarity route; the served page is refused with `search_projection_changed`; the cut window's page states the same reason and runs no inference (none observed at the model); no query vector outlives its request | Give the inference its own cap; run it before the exact routes; re-infer on a replayed page; cache query vectors |
````

### 1.55.13 §4.14 Q3-6

Was:

````text


## 5. Integration cases with the bound Codex build

````

Now:

````text

| Q3-6 KEYUNAVAIL-1 | D4 §10.3, §24 R-31 | A readable coordination record whose key the reader cannot read, beside one whose key it can; search for the readable key's text and for words of the first record's value | Each answer names one `key_unavailable` coordination part with a count of one, without scope or anything of the key; neither states absence; the coordination count is a lower bound; the first record is never an item | Search records whose key is unreadable; state absence over them; name their scope |

## 5. Integration cases with the bound Codex build

````

### 1.55.14 coverage §10.1–10.3

Was:

````text
TOPK-1, Q3-2, Q3-5 |
````

Now:

````text
TOPK-1, Q3-2, Q3-3, Q3-5, Q3-6 |
````

### 1.55.15 C-10.1-11

Was:

````text
| C-10.1-11 | `query_text` is required on a new search; a continuation and a re-issue carry none | Q3-2 | covered | D4 0.52 |
````

Now:

````text
| C-10.1-11 | `query_text` is required on a new search, refused with `plan_invalid{reason: query_text}` when absent; a continuation and a re-issue carry none | Q3-2 | covered | D4 0.52; refusal case for D4 0.53 |
````

### 1.55.16 C-10.1-13

Was:

````text
| C-10.1-12 | `plan_ref` re-issues a plan of the calling session, changing only its class and page size; any other argument or another session's plan is refused with `plan_invalid{reason: plan_ref}`; the new plan records `reissue_of` and starts at the first window | Q3-2 | covered | D4 0.52 |

````

Now:

````text
| C-10.1-12 | `plan_ref` re-issues a plan of the calling session, changing only its class and page size; any other argument or another session's plan is refused with `plan_invalid{reason: plan_ref}`; the new plan records `reissue_of` and starts at the first window | Q3-2 | covered | D4 0.52 |
| C-10.1-13 | A re-issue runs at the current snapshot, stays valid while the recording session lasts, and re-releases and charges again what earlier windows released | Q3-2 | covered | D4 0.53 |

````

### 1.55.17 C-10.3-12

Was:

````text
| C-10.3-12 | The engine cap covers the query embedding, computed after the exact routes from what they left | Q3-5 | covered | D4 0.52 |
````

Now:

````text
| C-10.3-12 | The engine cap covers the query embedding, computed after the exact routes from what they left | Q3-5 | covered | D4 0.52; Q3-5's oracle checks the exact items are decided first (D4 0.53) |
````

### 1.55.18 C-10.3-15 and -16

Was:

````text
| C-10.3-14 | A page of a window whose vector was served recomputes it and is refused with `search_projection_changed` when the window changed; a page of a window without a vector states its reason again without an inference | Q3-5 | covered | D4 0.52 |

````

Now:

````text
| C-10.3-14 | A page of a window whose vector was served recomputes it and is refused with `search_projection_changed` when the window changed; a page of a window without a vector states its reason again without an inference | Q3-5 | covered | D4 0.52 |
| C-10.3-15 | Readable coordination records with an unreadable key: one `key_unavailable` part with their count, no absence, a lower-bound coordination count | Q3-6 | covered | D4 0.53 (R-31) |
| C-10.3-16 | Candidate windows, cursors, blocks and key groups as §10.3 step 9 defines them | Q3-3, Q3-4 | covered | D4 0.53 |

````

### 1.55.19 C-10.10-15

Was:

````text
| C-10.10-15 | No `search` item fits: the envelope alone with one executable re-issue by `plan_ref`, naming the smallest class whose limits hold the page when the class's own do not, none when no class does | Q3-2 | covered | D4 0.52 |
````

Now:

````text
| C-10.10-15 | No `search` item fits: the envelope alone with one executable re-issue by `plan_ref` stating the page's `C_ref` and `G_ref`: at the smallest class whose limits hold the page when the class's own do not, none when no class does, at the same class without `max_content` when only `max_content` keeps it out, the owner's escalation when only the allowance does | Q3-2 | covered | D4 0.52; completed for D4 0.53 |
````

### 1.55.20 C-10.10-16 to -18

Was:

````text
| C-10.10-15 | No `search` item fits: the envelope alone with one executable re-issue by `plan_ref` stating the page's `C_ref` and `G_ref`: at the smallest class whose limits hold the page when the class's own do not, none when no class does, at the same class without `max_content` when only `max_content` keeps it out, the owner's escalation when only the allowance does | Q3-2 | covered | D4 0.52; completed for D4 0.53 |

````

Now:

````text
| C-10.10-15 | No `search` item fits: the envelope alone with one executable re-issue by `plan_ref` stating the page's `C_ref` and `G_ref`: at the smallest class whose limits hold the page when the class's own do not, none when no class does, at the same class without `max_content` when only `max_content` keeps it out, the owner's escalation when only the allowance does | Q3-2 | covered | D4 0.52; completed for D4 0.53 |
| C-10.10-16 | Every read of records but `explain_access` states `scope_note` in its envelope, an envelope-only one included | Q3-1, T17 | covered | D4 0.53 (R-34) |
| C-10.10-17 | The structure limit grows by 600 per further scope of `effective_scope`; every `search` envelope states `structure_ref` and `structure_limit` | Q3-1 | covered | D4 0.53 |
| C-10.10-18 | `max_content` bounds a `search` answer's memory text only | Q3-1 | covered | D4 0.53 |

````

### 1.55.21 C-16-11

Was:

````text
| C-16-11 | Page limit 30: exact total, `returned = 30`, `page_limit` | T165 | covered |  |
````

Now:

````text
| C-16-11 | Page limit 30: exact total, `returned = 30`, `page_limit` | T165 | covered | By direct entry from D4 0.53, since a session's structure limit cuts a 30-item page |
````

### 1.55.22 C-16-19

Was:

````text
| C-16-19 | A budget stop inside a first block of more than one group continues at the same cursor with half its groups | CAP-1, Q3-3 | covered | D4 0.52 |
````

Now:

````text
| C-16-19 | A budget stop inside a first block of more than one key group continues at the same cursor with half its key groups | Q3-3, CAP-1 | covered | D4 0.52; Q3-3's two-group trajectory for D4 0.53 |
````

### 1.55.23 C-16-20

Was:

````text
| C-16-20 | A first group no smaller block can decide ends the window without a window continuation, with one re-issue at the class with the next larger engine cap, none at the largest | Q3-3 | covered | D4 0.52 |
````

Now:

````text
| C-16-20 | A terminal window (a one-key-group first block, or fixed work that exhausted the cap, with or without ordered candidates) names what it kept and trimmed, offers no window continuation, and its last page offers one re-issue at the class with the next larger engine cap, none at the largest | Q3-3 | covered | D4 0.52; completed for D4 0.53 |
````

### 1.55.24 Appendix B counts

Was:

````text
Counts, computed from the rows below: covered 698, later-slice 3, not-testable 22, owner-blocked 3, partial 2, structural 31, total 759.
````

Now:

````text
Counts, computed from the rows below: covered 704, later-slice 3, not-testable 22, owner-blocked 3, partial 2, structural 31, total 765.
````
