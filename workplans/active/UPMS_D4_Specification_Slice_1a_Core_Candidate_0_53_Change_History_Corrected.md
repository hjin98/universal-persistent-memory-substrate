# UPMS D4 Specification, Change Map (Candidate 0.52 → 0.53)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.53 repairs `UPMS_D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md` and `UPMS_Slice_1a_Core_Increment_11a_D186_D187_Claude_Review.md`, both Claude reviews and not independent. Each replaced passage is quoted verbatim; applied in order to 0.52, the edits give 0.53 byte for byte. It corrects F-I11AR4-05 of Astra's round four (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_4_Astra_Review.md`): the reviewed map `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53_Change_History.md` dropped boundary newlines from two quoted passages, so it did not replay byte for byte. That map stays unchanged as reviewed; this one quotes every passage exactly.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52.md` | `36424df9b0cf9a4d1ceafd54b582bd988cc435089adda03b0366bda878309948` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53.md` | `db1e2829fe70044c13ed61ca3c5ebe72c009c3481d36a893091bdff562a50d90` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-P52-01 | The structure part rests on core candidate 6.30; §10.10 no longer says "two parts"; the task charge is marked as the author's proposal |
| SC-D186R-A | The structure limit grows by 600 per further scope (§10.10, §22) |
| P52-1 | The structure limit cuts pages, with a continuation; `page_size` is a maximum (§10.3 step 8) |
| P52-2 | §10.5 and §13.1 name the structure part; §10.10 states the three checks |
| P52-3 | Candidate windows are defined (§10.3 step 9); "key group" and "embedding window" are told apart |
| P52-4 | The candidate-cap row excepts the terminal window, which names what it kept and trimmed; the re-issue is on the last page; none at the largest cap is stated |
| P52-5 | Zero allowance and "no item fits" are told apart; the same-class call carries no `max_content` |
| P52-6 | The re-issue's snapshot, lifetime and repeated release, and the missing-`query_text` refusal, are stated |
| P52-12 | R-27, R-28, R-29 and R-33 state their limits and citations; §25 gains a trigger |
| P52-13 | Citations name D2 1.13 §7.3; the header bullet and "next larger class" are qualified |
| D186R-2 | The recovery states `estimated_structure_ref` |
| D186R-3 | `max_content` bounds the memory text only, stated (§10.10, R-33) |
| D186R-4 | Every `search` envelope states the structure fields |
| D186R-6 | `C_ref`'s meaning before and after schema version 23 is stated |
| D187R-1 | The terminal case includes a fixed-work stop with nothing ordered |
| D1 F-46.2 | Every read of records states the scope statement in its envelope (R-34) |

P52-7 and P52-8 are D2's (D2 1.13); P52-9 to P52-11 are the evidence's (evidence 1.55). D186R-1, D186R-5, D187R-2 and D187R-3 are the implementation's.

## Edits

### 0.53.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.52

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.53

````

### 0.53.2 kind: revision 0.53

Was:

````text
It is bound with D2 candidate 1.12, which adds the structure part to `X(τ)`, and evidence candidate 1.54. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52_Change_History.md`.
````

Now:

````text
**Revision 0.53** repairs the two Claude reviews of 0.52 and its realization, both not independent: `UPMS_D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md` and `UPMS_Slice_1a_Core_Increment_11a_D186_D187_Claude_Review.md`.
- The structure part rests on core candidate 6.30 instead of contradicting core's two-part rule (SC-P52-01).
- Its limit grows with the scopes an answer covers (SC-D186R-A).
- Candidate windows are defined (§10.3 step 9). The terminal window, the page cut by structure and the re-issue are stated completely.
- Every read of records carries the scope statement in its envelope (D1 F-46.2).

It is bound with core candidate 6.30, D2 candidate 1.13 and evidence candidate 1.55. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_53_Change_History.md`.
````

### 0.53.3 kind: header bullet

Was:

````text
- a window whose first group no budget decides ends with one re-issue at the class with the next larger engine cap (§16, D-187);

````

Now:

````text
- a window whose first key group no budget decides ends with one re-issue at the class with the next larger engine cap, where one exists (§16, D-187);

````

### 0.53.4 author

Was:

````text
recorded as D-186 to D-190. No subagents were used.
````

Now:

````text
recorded as D-186 to D-190; revision 0.53 under the owner's delegation of regular decisions (D-147). No subagents were used in writing it; the two reviews it repairs were Claude subagents'.
````

### 0.53.5 parents

Was:

````text
and D2 candidate 1.12, which adds the structure part to `X(τ)` and bounds it (D-186); this revision is conditional on D2 1.12's ratification.
````

Now:

````text
and D2 candidate 1.12, which adds the structure part to `X(τ)` and bounds it (D-186); this revision is conditional on D2 1.12's ratification. **For revision 0.53:** core candidate 6.30 and D2 candidate 1.13, in place of D2 1.12; this revision is conditional on their ratification.
````

### 0.53.6 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_54.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_55.md` (the acceptance evidence)
````

### 0.53.7 how to read

Was:

````text
"D2 §n" D2 1.11 (D2 candidate 1.12 for §2's `X(τ)` and the structure part),
````

Now:

````text
"D2 §n" D2 1.11 (D2 candidate 1.13 for §2's `X(τ)` and `G`, §7.3, §7.4 and §10.7; core candidate 6.30 for core §10.4.2 items 2 and 7 and core §14.2's query limits and context allocation),
````

### 0.53.8 §9.2 embedding window

Was:

````text
under version 1, one per window of a span;
````

Now:

````text
under version 1, one per embedding window of a span;
````

### 0.53.9 §10.1 plan_ref

Was:

````text
The re-issue records a new plan with `reissue_of` and starts at the plan's first window (D-187, reading R-32).

````

Now:

````text
The re-issue records a new plan with `reissue_of` and starts at the plan's first window (D-187, reading R-32).
- A new search without `query_text` is refused with `plan_invalid{reason: query_text}`. A re-issue runs at the current snapshot under current eligibility, like a new search. Its plan reference stays valid while the session that recorded the plan lasts. Since a re-issue starts again at the first window, items an earlier window released are released again and charged to the task allowance again.

````

### 0.53.10 §10.3 step 7 per build

Was:

````text
   - **Per build.** Each build of a response, a reassembled one too (§13.1), runs under the whole cap. So a reassembled response can spend up to four caps, and no per-request hard cap is claimed (reading R-27).

````

Now:

````text
   - **Per build.** Each build of a response, a reassembled one too (§13.1), runs under the whole cap. A response is built at most four times (**initial default**, §22), so it can spend up to four caps, and no per-request hard cap is claimed (core candidate 6.30 §14.2, reading R-27).

````

### 0.53.11 §10.3 step 8 structure cut

Was:

````text
When the content bound of §10.10 cuts a page, exact items are kept before proposals, and the cut is reported (§10.5).

````

Now:

````text
When the content bound or the structure limit of §10.10 cuts a page, exact items are kept before proposals, and the cut is reported with a continuation (§10.5). `page_size` is a maximum. Through a session, a page of the default size holds fewer items whenever its structure exceeds the class's structure limit: about eight at recall, as the pinned tokenizer measured a one-item answer. The 30-item page limit of §16 is reached only by direct entry.
9. **Candidate windows** (the terms of §16 and readings R-28 to R-30).
   - A candidate's **key** is `(commit position, key group, revision)`. A **key group** is a record with its renderings, which take its position.
   - A **window** is one execution of the plan over the key-ordered population after a **cursor**: it releases at most the candidate cap and is cut only at a key group's end. A search's **first window** runs from the **first cursor**, the start of the population; a continuation's window starts after the last key an earlier window released.
   - A window's **fixed work** is eligibility, the coordination population and identifier resolution, done once per window. It then evaluates the population in key-ordered **blocks**: the first of about 256 items (**initial default**), each next block twice as large, up to 20,000.
   - A **page of a window** is one response of that window's items, paged by its continuation tokens. Every page of a window runs the window again and must reproduce it.

````

### 0.53.12 §10.10 parts

Was:

````text
has two parts (core §10.4.2 item 2):

````

Now:

````text
has a control envelope and, when it returns memory, content; a `search` answer also has a structure part (core candidate 6.30 §10.4.2 item 2):

````

### 0.53.13 §10.10 structure limit and charge

Was:

````text
  - `G_ref` is at most the class's **structure limit** (**initial default**: orientation 2,500; recall 6,000; explanation and decision basis 12,000 reference tokens).
  - The task allowance is charged with both parts: a `search` answer draws down `C_ref + G_ref` (D2 1.12 §2).

````

Now:

````text
  - `G_ref` is at most the class's **structure limit** (**initial default**: orientation 2,500; recall 6,000; explanation and decision basis 12,000 reference tokens; each plus 600 per scope of the answer's `effective_scope` beyond the first). Each scope adds its watermark tokens, its identity and its coverage entries, so a fixed limit could not hold an answer over many scopes (core candidate 6.30 §14.2).
  - The task allowance is charged with both parts: a `search` answer draws down `C_ref + G_ref` (D2 1.13 §7.3; the author's proposal with D-186's realization, core candidate 6.30 §10.4.2 item 2).
  - A `search` answer is released only when `C_ref` ≤ min(class limit, `max_content`), `G_ref` ≤ its structure limit and `C_ref + G_ref` ≤ the remaining task allowance. `max_content` bounds the memory text only, so a `search` answer with `max_content: 1` can still release up to its structure limit (reading R-33).
  - Until schema version 23, a release record's `C_ref` was the whole content of every result. From it on, a `search` answer's `C_ref` is its memory text, and its record also stores `G_ref`.

````

### 0.53.14 §10.10 envelope

Was:

````text
- The **control envelope** (§10.5), of size `E_ref`, carries no memory text, is at most 256 reference tokens (**initial default**, core §14.2), is not charged to the task allowance, and is always sent.

````

Now:

````text
- The **control envelope** (§10.5), of size `E_ref`, carries no memory text, is at most 256 reference tokens (**initial default**, core §14.2), is not charged to the task allowance, and is always sent. The envelope of every read of records (every read but `explain_access`, whose envelope reports the reader's own rights), an envelope-only one included, states `scope_note: "results cover only records you may read"` (D1 F-46.2, core candidate 6.30 §10.4.2 item 2). Every `search` envelope, an envelope-only one included, states `sizes.structure_ref` and `bounds.structure_limit`.

````

### 0.53.15 §10.10 zero allowance

Was:

````text
- When the content allowance is zero, because the task allowance is spent or `max_content` is smaller than any item needs,
````

Now:

````text
- When the content allowance is zero, that is, the smallest of the class's limit, `max_content` and the remaining task allowance is zero or less, because the task allowance is spent or `max_content` is zero,
````

### 0.53.16 §10.10 no item fits

Was:

````text
- **No `search` item fits.** When the allowance is not zero but no item of a `search` page fits, the answer is the envelope alone, `budget_limited`. Its one next call is executable:

````

Now:

````text
- **No `search` item fits.** When that allowance is positive but no one-item `search` page fits, the answer is the envelope alone, `budget_limited`. Its one next call is executable:

````

### 0.53.17 §10.10 offered call

Was:

````text
  - Where the class's limits hold the page but `max_content` does not, the call re-issues at the same class, since `max_content` is delivery context. Where only the remaining task allowance keeps it out, the call is the owner's escalation (§10.6).
  - It states the page's `C_ref` as `estimated_content_ref`.

````

Now:

````text
  - Where the class's limits hold the page but `max_content` does not, the call re-issues at the same class and carries no `max_content`, since `max_content` is delivery context. Where only the remaining task allowance keeps it out, the call is the owner's escalation (§10.6).
  - It states the one-item page's `C_ref` as `estimated_content_ref` and its `G_ref` as `estimated_structure_ref`; the allowance it needs is their sum.

````

### 0.53.18 §13.1 sizes

Was:

````text
and commits a release record, with the result's `C_ref` and `E_ref` (§10.10),
````

Now:

````text
and commits a release record, with the result's `C_ref`, `G_ref` and `E_ref` (§10.10),
````

### 0.53.19 §10.5 envelope fields

Was:

````text
`sizes{content_ref, envelope_ref}`, `bounds{class_limit, requested_limit, task_remaining}`, and `next_calls[]`, the cheapest calls that obtain what was left out, each with its estimated content size.
````

Now:

````text
`sizes{content_ref, envelope_ref}`, `bounds{class_limit, requested_limit, task_remaining}`, and `next_calls[]`, the cheapest calls that obtain what was left out, each with its estimated content size; a read's `scope_note`; and, for `search`, `sizes.structure_ref` and `bounds.structure_limit` (§10.10).
````

### 0.53.20 §16 candidate cap continuation

Was:

````text
| Candidate cap: 200 candidates | Candidate generation stops; the total is a lower bound; coverage records the event `candidate_cap` with a continuation. Similarity proposals
````

Now:

````text
| Candidate cap: 200 candidates | Candidate generation stops; the total is a lower bound; coverage records the event `candidate_cap` with a continuation, except in a terminal window (next row), which offers no window continuation and names what it trimmed as `checked candidates after the cap`. Similarity proposals
````

### 0.53.21 §16 work budget terminal

Was:

````text
A stop while the window's first block is evaluated, with more than one group in it, continues at the same cursor with a first block of half its groups. When no smaller block can help, the window keeps what it checked, is budget-limited and offers no window continuation. That is when the stop leaves the first group undecided and the block is one group, or when the window's fixed work alone exhausted the cap. Its one next call then re-issues the plan by `plan_ref` from the first window, at the class with the next larger engine cap: orientation to recall, recall to explanation. At the largest cap, none is offered (D-187, reading R-29) |

````

Now:

````text
A stop that leaves the window's first key group undecided, while its first block (§10.3 step 9) is evaluated and holds more than one key group, continues at the same cursor with a first block of half its key groups. When no smaller block can help, the window is **terminal**: it keeps what it checked up to the candidate cap, names what it kept and what it trimmed, is budget-limited and offers no window continuation. That is when the first block is one key group, or when the window's fixed work alone exhausted the cap, whether or not any candidate was ordered. Page continuations of its own items still run; its last page's one next call re-issues the plan by `plan_ref` from the first window, at the class with the next larger engine cap: orientation to recall, recall to explanation (reading D-187's "next larger class" by engine cap, since decision basis has explanation's cap). At the largest cap no next call is offered, and the answer is `budget_limited` with no continuation (D-187, reading R-29) |

````

### 0.53.22 §22 structure limit

Was:

````text
| Structure limit of a `search` answer | Orientation 2,500, recall 6,000, explanation and decision basis 12,000 reference tokens. A one-item answer's structure measured about 1,950 with the pinned tokenizer, so orientation holds one item and recall about eight | §10.10 |

````

Now:

````text
| Structure limit of a `search` answer | Orientation 2,500, recall 6,000, explanation and decision basis 12,000 reference tokens, each plus 600 per further scope. A one-item answer's structure over one scope measured about 1,950 with the pinned tokenizer, so orientation holds one item and recall about eight | §10.10 |
| Builds of one response | At most 4: the first and up to three after an item failed its release check | §10.3 step 7, §13.1 |

````

### 0.53.23 §24 R-27

Was:

````text
| R-27 | The engine cap covers the query embedding and applies to each build of a response. Internal tokens are counted only for an inference that started. Only a timeout within 5 ms of the deadline counts as the cap's stop. No query vector is cached | D-188 disposes of SC-R10-B. D2 §7.3–§7.4 cap "elapsed engine time", and D4 §10.3 step 7 caps execution. Round twelve of 11a found a process-wide query-vector cache at odds with core §14.2's plaintext rule | A per-request hard-cap claim, which would need a cap shared across reassembled builds; bench latency at the class caps |
````

Now:

````text
| R-27 | The engine cap covers the query embedding and applies to each build of a response, at most four builds (§22). Internal tokens are counted only for an inference that started. Only a timeout within 5 ms of the deadline counts as the cap's stop. No query vector is cached. **Stated limits:** the inference holds the window's read transaction for up to 1 s; a model that hangs at orientation or recall is reported as the cap's stop | D-188 disposes of SC-R10-B; core candidate 6.30 §14.2 states the per-build work budget. Round twelve of 11a found a process-wide query-vector cache at odds with core §14.2's plaintext rule | A per-request hard-cap claim, which would need a cap shared across builds; bench latency at the class caps |
````

### 0.53.24 §24 R-28

Was:

````text
| R-28 | A page of a window whose vector was served recomputes it and is refused if the window changed. A page of a window that had no vector replays that window's reason from a closed set: the cap's cut, a capture in progress, a saturated worker or a model error | D-188 accepts R13-1 as a stated limit. Reproducing a served window's proposals would need a request-scoped vector store under core §14.2 | An owner requirement that pages reproduce a served window's proposals |
````

Now:

````text
| R-28 | A page of a window whose vector was served recomputes it and is refused if the window changed. A page of a window that had no vector replays that window's reason from a closed set: the cap's cut, a capture in progress, a saturated worker or a model error. **Stated limit:** under the same load a restarted search can be refused again; no bound on progress is claimed | D-188 accepts R13-1 as a stated limit. Reproducing a served window's proposals would need a request-scoped vector store under core §14.2 | An owner requirement that pages reproduce a served window's proposals |
````

### 0.53.25 §24 R-29

Was:

````text
| R-29 | A budget stop that leaves the first group undecided, with no smaller block to try, ends the window without a window continuation. Its last page offers one re-issue at the class with the next larger engine cap | Core §9.5 promises a continuation token, but a token at the same cursor and block would only repeat. D-187 accepts the terminal case as a stated budget limit, with one escalating re-issue | Resumable fixed work, a D3 change: segment-level resumption inside an evaluation |
````

Now:

````text
| R-29 | A terminal window (§16) offers no window continuation; its last page offers one re-issue at the class with the next larger engine cap, where one exists, and says when none does | D4 §16's candidate-cap row promises a continuation, and D1 Definition 16.5 asks coverage to state how to continue; a token at the same cursor and block would only repeat. D-187 accepts the terminal case as a stated budget limit, with one escalating re-issue | Resumable fixed work, a D3 change: segment-level resumption inside an evaluation |
````

### 0.53.26 §24 R-33

Was:

````text
| R-33 | A `search` answer's memory text is its items' excerpts, each counted in the JSON and in the rendering. Its structure part has a per-class bound of its own. The task allowance is charged with both. Other results count their whole content texts as `C_ref` until they are converted, which over-counts their memory text | D-186 disposes of SC-R10-A by option (a): D2 §2 defines `C` as the memory text, and a one-item answer's structure (about 1,950 reference tokens) exceeds orientation's 1,500 | Owner-set structure limits; a result whose structure cannot be bounded per class |
````

Now:

````text
| R-33 | A `search` answer's memory text is its items' excerpts, each counted in the JSON and in the rendering. Its structure part has a per-class limit that grows per scope. The task allowance is charged with both. `max_content` bounds the memory text only. **Stated limits:** other results count their whole content texts as `C_ref` until they are converted, which over-counts their memory text; `discover` and `get_context`, whose answers are mostly structure, can therefore overflow orientation's limit as `search` did (SC-R10-A) | D-186 disposes of SC-R10-A by option (a): D2 §2 defines `C` as the memory text, and a one-item answer's structure (about 1,950 reference tokens) exceeds orientation's 1,500. Core candidate 6.30 §10.4.2 item 2 gives the structure part its place | Owner-set structure limits; the conversion of `discover` and `get_context`; a result whose structure cannot be bounded per class and scope |
````

### 0.53.27 §24 R-34

Was:

````text


## 25. Reopen triggers
````

Now:

````text

| R-34 | The envelope of every read of records (all but `explain_access`) carries the scope statement, so an envelope-only answer states that results cover only records the reader may read | D1 F-46.2: the statement is made "whether or not hidden matches exist"; D4 0.51's envelope-only answers omitted it | A reader-facing rendering of envelope-only answers that states it instead |

## 25. Reopen triggers
````

### 0.53.28 §25 trigger

Was:

````text
or any reading of §24 is found to change a parent.
````

Now:

````text
a `discover` or `get_context` answer overflows its class's limit through its structure (R-33); or any reading of §24 is found to change a parent.
````
