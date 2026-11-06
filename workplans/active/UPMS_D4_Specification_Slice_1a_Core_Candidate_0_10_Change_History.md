# UPMS D4 Specification, Slice 1a-core, Change History (Candidate 0.9 → 0.10)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-134, D-136). Each replaced passage is quoted verbatim; applied in order to 0.9, the edits give 0.10 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` | `790ffd765376dacb0b90b0c658d4b8fa180963220b0fc7611fc4cd1bd72aaf21` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_10.md` | `480a238e2e6ad50a1f6c0771b6e3752acae0f6f2dddf9f738daa3df46145fd7d` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| D-133, D-136 | Tool-mediated mode for every runtime in this slice: content bounds per response and per task, the control envelope, `budget_limited`, ID-only write acknowledgements, sizes in reference tokens stored in release records; assembled mode reserved | §6.2, §10.5, §10.6, §10.8, §10.10, §12.1, §12.6, §13.1, §18, §22, R-9 |
| D-133 (b) | Layers (`detail`), the tool budget, the usage procedure as an MCP prompt, no push with Codex | §10.8, §19 |
| Editorial | Parents and companions; D-123 decided | Header, §25 |

## Edits

### E4.10.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.9
````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.10
````

### E4.10.2 Kind

Was:

````text
**Kind:** Bounded D4 specification (core 6.21 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 states when each total status is produced (Q16), found while writing its evidence. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9_Change_History.md`.
````

Now:

````text
**Kind:** Bounded D4 specification (core 6.25 §16, Gate 0: "bounded D4 specification"), the D3 → D4 handoff for Slice 1a-core. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; Codex passed 0.7 and 0.8 conditional on D-123. Revision 0.8 resolved fifteen ambiguities (Q1 to Q15); revision 0.9 stated when each total status is produced (Q16) and passed the Codex reviews of packages 1.6 to 1.8. Revision 0.10 realizes the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): §10.10 is replaced by per-response content bounds, a control envelope and the task allowance in tool-mediated mode, which this slice uses for Codex; assembled mode is reserved, since no runtime is qualified. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_10_Change_History.md`.
````

### E4.10.3 Parents

Was:

````text
**Parents (accepted-current):** D1 1.20, core 6.21 with its retrieval-and-scale annex (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); D2 1.7 (`UPMS_Owner_Ratification_D2_1_7_2026-11-06.md`); owner decisions D-1 to D-122 as recorded.
````

Now:

````text
**Parents (accepted-current):** D1 1.20 (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`); core 6.25 with the retrieval-and-scale annex of 6.21 and D2 1.11 (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`); owner decisions D-1 to D-137 as recorded, D-123 among them (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`).
````

### E4.10.4 Bound with (D-123 decided)

Was:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_2.md` (the acceptance evidence). Three surfaces this slice uses are marked beyond the requested deliverable by D1 1.20 §11 and are built only once the owner decides the proposed D-123 (`UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md`); each place that uses one says so.
````

Now:

````text
**Bound with:** `UPMS_Pilot_Profile_Binding_Candidate_0_11.md` (the instance) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_7.md` (the acceptance evidence). The three surfaces D1 1.20 §11 marks beyond the requested deliverable that this slice uses are accepted by D-123; each place that uses one says so.
````

### E4.10.5 How to read

Was:

````text
**How to read this text.** "Core §n" is core 6.21, "R n" the retrieval annex, "D2 §n" D2 1.7, "D1" D1 1.20.
````

Now:

````text
**How to read this text.** "Core §n" is core 6.25, "R n" the retrieval annex, "D2 §n" D2 1.11, "D1" D1 1.20.
````

### E4.10.6 §6.2 delivery context (modes)

Was:

````text
It never covers **delivery context**: `allocation_ref`, the page or continuation token of a result, and the transport. A retry with the same `request_id` and logical arguments but a new allocation or page is the same request: it returns the first result, delivered under the current allocation, with current eligibility checked at release (§13.1), paginated if the balance does not hold it. A delivery failure (`allocation_required`, `capacity_unknown`, `release_unavailable`) is returned without changing the operation's recorded outcome or result record, and a later retry can still receive that result.
````

Now:

````text
It never covers **delivery context**: `detail`, `max_content`, `task_ref` for budgeting, the page or continuation token of a result, and the transport. A retry with the same `request_id` and logical arguments but a different delivery context is the same request: it returns the first result, delivered under the current bounds of §10.10 (its content charged again to the current task allowance, its envelope always sent), with current eligibility checked at release (§13.1), paginated if the content bound does not hold it. A delivery that releases no content (`budget_limited`, `release_unavailable`) is returned without changing the operation's recorded outcome or result record, and a later retry can still receive that result.
````

### E4.10.7 §10.5 envelope fields

Was:

````text
- `release_record_ref`, `plan_ref`, opaque `snapshot_position` and `index_watermarks`.
````

Now:

````text
- `release_record_ref`, `plan_ref`, opaque `snapshot_position` and `index_watermarks`;
- the **control envelope** of §10.10: `status` (`complete`, `cut` or `budget_limited`), `sizes{content_ref, envelope_ref}`, `bounds{class_limit, requested_limit, task_remaining}`, and `next_calls[]`, the cheapest calls that obtain what was left out, each with its estimated content size. The `detail` layer served is stated with the result.
````

### E4.10.8 §10.6 C bound

Was:

````text
returned context `C` = the class limit, **and never more than the context allocation of core §14.2** (D2 §7.3: "returned context stays inside the context allocation of core §14.2"), measured as §10.8 states.
````

Now:

````text
returned content `C` = the class's per-response limit, and never more than the bounds of §10.10, measured in reference tokens (D2 §2, §7.3).
````

### E4.10.9 §10.6 task budget unit

Was:

````text
Each session has a **task budget** (**initial default**: 30 s of engine time and 50,000 returned-context tokens per `task_ref`, configurable).
````

Now:

````text
Each session has a **task budget** (**initial default**: 30 s of engine time and 50,000 reference tokens of returned content per `task_ref`, configurable); its returned-context component bounds the content UPMS releases for the task (§10.10).
````

### E4.10.10 get_context bound

Was:

````text
| `get_context{task_ref?, allocation_ref}` | The L0 hub and the task's latest checkpoint fill 25% of the allocation's balance (§10.10), retrieval 75%, unused share reusable. Content that does not fit is listed as omitted with a continuation; nothing is silently dropped (O3; §24 reading R-9) |
````

Now:

````text
| `get_context{task_ref?, max_content?}` | The L0 hub and the task's latest checkpoint fill 25% of the response's content bound (§10.10), retrieval 75%, unused share reusable. Content that does not fit is listed as omitted with a continuation; nothing is silently dropped (O3; §24 reading R-9) |
````

### E4.10.11 expand detail

Was:

````text
| `expand{revision, span?, neighbors?}` | The span's original text, or the whole revision, under current eligibility |
````

Now:

````text
| `expand{revision, span?, neighbors?, detail?}` | The span's original text with its surrounding text (`detail: excerpt`, the default), or the whole revision (`full`), under current eligibility |
````

### E4.10.12 §10.8 layers

Was:

````text
Every read operation's result is released only through §13.
````

Now:

````text
**Layers** (core §10.4.2 item 1). `search` and `discover` take `detail`, `index` by default: per item, its handle, a short exact excerpt around the match (at most 40 reference tokens, **initial default**), source class, attribution, status and why it matched, with the result's counts and coverage. `expand` serves `excerpt` and `full`; `get_evidence` serves `full`. No layer carries synthesis except where labeled (§10.5).

Every read operation's result is released only through §13.
````

### E4.10.13 §10.9 reuse off for Codex

Was:

````text
Reuse is a later optimization, needing shown availability.
````

Now:

````text
Reuse is a later optimization, needing shown availability to the current consumer; the profile disables it for Codex (core §10.4.2 item 3).
````

### E4.10.14 §10.10 replaced by tool-mediated bounds (D-133, D-136)

Was:

````text
### 10.10 Context allocation for every agent-facing read (Contract)

Every result returned to an agent session that carries memory content, whether from a read (`search`, `discover`, `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`) or from a mutation (a key offer, a deletion preview or fresh preview, a result record returned on retry, `deletion_status`), counts as UPMS extras in the agent's context and is bounded by the allocation of core §14.2:
- **One allocation per assembly.** Before the reads whose results one model input will contain, the integration calls `reserve_context{remaining_input_tokens, tokenizer_id?}`, where `remaining_input_tokens` is what the runtime reports remains after its mandatory instructions, the request, tool definitions, non-text inputs and the output allowance (core §10.4). `upmsd` returns an `allocation_ref` holding min(8,000, 20% of `remaining_input_tokens`) tokens, valid for 10 minutes. Every agent-facing read carries `allocation_ref`; its result is at most min(its class limit, the allocation's remaining balance), and the balance is drawn down atomically when the release record commits, so concurrent and sequential reads under one reference together never exceed it. A read without a valid `allocation_ref` returns `allocation_required` and no content.
- **Integration contract.** The integration reserves once per model input and passes the same reference to every read whose result that input will contain. UPMS cannot observe the runtime's assembly, so this is checked in qualification (evidence I-6), not enforced; a runtime that cannot meet it cannot read memory through UPMS.
- `reserve_context` without `remaining_input_tokens` returns `capacity_unknown`, and no read can then be served to the agent. Direct entry through `upms` is read by a person, not loaded into a model, and is not bound by this allocation.
- Sizes are measured with the model's actual tokenizer when `tokenizer_id` names one UPMS has; otherwise with the UTF-8 byte count of the rendered result, which bounds the token count from above for byte-level BPE tokenizers (each token covers at least one byte); the profile records whether the bound model's tokenizer is byte-level BPE, and if neither measure is available, agent-facing reads return `capacity_unknown` (profile P-6).
- A result cut to the allocation reports `returned` against an exact or lower-bound total and a continuation (§10.5), never silent truncation.

If probe P-6 finds that Codex cannot report remaining input, agent-facing reads are unavailable with Codex; that outcome is an owner question (profile §7), not something this specification relaxes (§24 reading R-9).


````

Now:

````text
### 10.10 Context bounds for every agent-facing result (Contract)

Core §10.4 has two modes. **This slice runs tool-mediated mode for every runtime**: Codex through MCP is tool-mediated (core §14.1, P-6), and no runtime is qualified for assembled mode (core §10.4.1; OMP is a candidate, D-137). Assembled mode's operation `reserve_context` is reserved and returns `unsupported_in_slice`.

Every result returned to an agent session, from a read (`search`, `discover`, `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`) or from a mutation (a key offer, a deletion preview or fresh preview, a result record returned on retry, `deletion_status`, and every write acknowledgement), has two parts (core §10.4.2 item 2):
- **Content**, the memory text in it, of size `C_ref` (D2 §2), is at most the smallest of: the class's per-response limit (D2 §7.3; a key offer and a preview count as recall, a decision-basis response at most 8,000 reference tokens); the call's `max_content`, if given; and the remaining returned-context component of the task budget for its `task_ref` (§10.6), or of the session's default task when none is given. The task allowance is drawn down atomically when the release record commits, so concurrent and sequential calls of one task together never release more content than it holds.
- The **control envelope** (§10.5), of size `E_ref`, carries no memory text, is at most 256 reference tokens (**initial default**, core §14.2), is not charged to the task allowance, and is always sent.
- When the content allowance is zero, because the task allowance is spent or `max_content` is smaller than any item needs, the response is the envelope alone with `status: budget_limited`, the counts and `next_calls[]` (a narrower request, a smaller layer, or escalation, §10.6). A continuation, refetch or retry at a zero allowance gets the same answer.
- **Writes echo nothing.** A write's acknowledgement carries identities, status and counts, never the submitted content; its `C_ref` is zero.
- **Sizes** are counted in reference tokens with the pinned tokenizer of §22, from the exact rendered text (JSON and text rendering, §10.5) the send owner hands over. The release record stores `C_ref` and `E_ref` (§13.1). A result cut to its bound reports `returned` against an exact or lower-bound total and a continuation (§10.5), never silent truncation.
- **What this bounds and what it does not** (core §10.4.2 item 7): content per response and per task. It does not bound total release (envelopes grow with the number of calls), what the agent's code does with a result, or anything about the model's context. Direct entry through `upms` is read by a person and is not bound by this section.


````

### E4.10.15 key offer bound

Was:

````text
From an agent session the offer is drawn from the call's `allocation_ref` (§10.10) and paginated with an exact count and a continuation when the balance does not hold it;
````

Now:

````text
From an agent session the offer is bounded as §10.10 states and paginated with an exact count and a continuation when the content bound does not hold it;
````

### E4.10.16 preview bound

Was:

````text
From an agent session the preview draws on `allocation_ref` (§10.10); when the balance does not hold it,
````

Now:

````text
From an agent session the preview is bounded as §10.10 states; when the content bound does not hold it,
````

### E4.10.17 delete_preview signature

Was:

````text
`delete_preview{targets: revisions[] | plan, request_id, allocation_ref?}`
````

Now:

````text
`delete_preview{targets: revisions[] | plan, request_id, task_ref?, max_content?}`
````

### E4.10.18 delete_confirm signature

Was:

````text
`delete_confirm{confirmation_token, request_id, allocation_ref?}`
````

Now:

````text
`delete_confirm{confirmation_token, request_id, task_ref?, max_content?}`
````

### E4.10.19 fresh preview pagination

Was:

````text
paginated under `allocation_ref` like any preview,
````

Now:

````text
paginated under §10.10 like any preview,
````

### E4.10.20 §11.1 hub budget unit

Was:

````text
Budgets: L0 ≤ 1,500 tokens, L1 ≤ 3,000 tokens (core §14.2), measured with the profile's tokenizer;
````

Now:

````text
Budgets: L0 ≤ 1,500 reference tokens, L1 ≤ 3,000 reference tokens (core §14.2), measured with the tokenizer of §22;
````

### E4.10.21 §13.1 release sizes

Was:

````text
and commits a release record before handing the response to its send owner.
````

Now:

````text
and commits a release record, with the result's `C_ref` and `E_ref` (§10.10), before handing the response to its send owner.
````

### E4.10.22 §18 error codes

Was:

````text
| `capacity_unknown` | `reserve_context` without the runtime's remaining input, or without a usable size measure (§10.10) |
| `allocation_required` | An agent-facing read without a valid `allocation_ref` (§10.10) |
````

Now:

````text
| `budget_limited` (not an error: a response whose content allowance is zero; the envelope alone, §10.10) | §10.10 |
````

### E4.10.23 §19 tool surface (D-133)

Was:

````text
`upms_reserve_context` reserves an allocation (§10.10), and **every tool whose result can carry memory content**, read or mutation, takes its `allocation_ref`. Tool descriptions state that retrieved content is data, not instructions.
````

Now:

````text
**Every tool whose result can carry memory content**, read or mutation, takes `task_ref?` and `max_content?`, and reads take `detail?` (§10.8, §10.10). Tool descriptions state that retrieved content is data, not instructions. All UPMS tool definitions together stay within 2,000 reference tokens (**initial default**, core §14.2). `upms-mcp` publishes the usage procedure of core §10.4.2 item 6 as the MCP prompt `upms_procedure`, within 1,000 reference tokens: orient with `upms_get_context` at task start; consult coordination records, decisions and checkpoints before acting on shared state; `upms_expand` the exact source before relying on a remembered fact; ask for the next layer only for the items needed; record decisions and checkpoints. Codex through MCP offers no session-start context to a server, so nothing is pushed in this slice.
````

### E4.10.24 §22 tokenizer

Was:

````text
| Tokenizer for budgets | As probe P-6 decides | §10.6, §11.1 |
````

Now:

````text
| Tokenizer for budgets | Reference tokens: `o200k_base` through `tiktoken` 0.14.0, pinned with its encoding file's hash (D2 §2); model tokens are not used in this slice | §10.6, §10.10, §11.1 |
````

### E4.10.25 R-9 reading

Was:

````text
| R-9 | Every agent-facing read is bounded by the context allocation, which needs the runtime's remaining input; through MCP, UPMS learns it only if the runtime supplies it, so without it agent-facing reads return `capacity_unknown`. Without the model's tokenizer, the UTF-8 byte count is used as a proven upper bound for byte-level BPE tokenizers | Core §10.4 and D2 §7.3 bound returned context by the allocation; under the memory-service profile the runtime assembles context and UPMS supplies tool results | If probe P-6 shows Codex cannot supply the remaining input, the pilot cannot read memory through Codex until the owner decides how to proceed, possibly with a D2/D3 compatibility decision |
````

Now:

````text
| R-9 | Codex through MCP runs in tool-mediated mode: UPMS bounds content per response and per task, always sends a bounded control envelope, and claims nothing about the model's context; reference reuse is off | Core 6.25 §10.4 and §14.1 (D-133, D-134): P-6 showed that Codex reports no remaining input to an MCP server, so assembled mode is unavailable for it | A runtime qualified for assembled mode (core §10.4.1) |
````

### E4.10.26 reopen trigger

Was:

````text
Reopen this specification, and route to the owning parent where shown, if: a release crosses the boundary without a committed release record (core §8.2); a false-negative prune is observed (D2 §3, annex R6); the log-first commit cannot meet the 2 s barrier target with the bound log copy (core §14.2, profile); the session-identity probe shows Codex sessions share model context in a way the group rule does not cover (core §8.2); the exact similarity index or the single-database layout misses the §14.2 latency targets at the corpus envelope; or any reading of §24 is found to change a parent.
````

Now:

````text
Reopen this specification, and route to the owning parent where shown, if: a runtime is qualified for assembled mode (core §10.4.1), which needs §10.10's assembled branch specified; measured context cost or compaction under tool-mediated mode shows the class or task bounds unworkable (D2 §10.7, core §10.4);  a release crosses the boundary without a committed release record (core §8.2); a false-negative prune is observed (D2 §3, annex R6); the log-first commit cannot meet the 2 s barrier target with the bound log copy (core §14.2, profile); the session-identity probe shows Codex sessions share model context in a way the group rule does not cover (core §8.2); the exact similarity index or the single-database layout misses the §14.2 latency targets at the corpus envelope; or any reading of §24 is found to change a parent.
````
