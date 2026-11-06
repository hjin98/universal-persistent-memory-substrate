# UPMS Evidence Specification, Slice 1a-core, Change History (Candidate 0.8 → 0.9)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.9 repairs the Codex review of 0.8 (`UPMS_Gate0_Specification_0_8_Independent_Review.md`, NO-PASS) and reconciles every D4 contract with a stimulating case. The D4 specification and the profile stay at revision 0.7. Each replaced passage is quoted verbatim; applied in order to 0.8, the edits give 0.9 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_8.md` | `f189ef909a2846e2c8132d9e493889186253917778758e61af7e1f81a877f658` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_9.md` | `3f79e81e043f49eecdd28717b123ca4d34a35a58d62edebdcc17437a6c72c177` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-32 | New SUPP-1, both sides and lifting, with both mutants | §4.7 |
| F-G0-33 | New SUMM-1: missing, corrupt and unknown-version summaries and damaged statistics, with a known match | §4.7 |
| F-G0-34 | New AUTH-1 at the real socket, with the credential-bypass mutant | §4.7 |
| Review §4.3, coverage basis | Every D4 contract mapped to stimulating cases (§8.1); gaps found in the walk-through closed by S-7, GRANT-1, TOKEN-1, SLICE-1, POS-1, DENY-1, FRAME-1, HIST-1, OVL-1, COORD-1, KMS-1, CONF-1 and by extensions of T10, T04, T60, T163, ML-1 and P-RES | §4, §8.1 |

## Edits

### E.9.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.8
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 0.9
````

### E.9.2 Kind

Was:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revisions 0.2 to 0.7 repaired the Codex reviews of 0.1 to 0.6; revision 0.8 repairs the Codex review of 0.7 (`UPMS_Gate0_Specification_0_7_Independent_Review.md`, NO-PASS for this text), whose findings concern only this text. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_8_Change_History.md`.
````

Now:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification. Revisions 0.2 to 0.8 repaired the Codex reviews of 0.1 to 0.7; revision 0.9 repairs the Codex review of 0.8 (`UPMS_Gate0_Specification_0_8_Independent_Review.md`, NO-PASS) and, as that review advised, reconciles every D4 contract with a case that actually stimulates it (§4.7, §8.1). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_9_Change_History.md`.
````

### E.9.3 S-7 (reconciliation)

Was:

````text
| S-1 | Only `upmsd` writes canonical tables; workers have no grant on them; `upms-mcp` and `upms` hold no database credentials (D4 §3.1) | Inspect database role grants and process configuration; attempt a canonical write with the worker role | Worker role granted `INSERT` on `record` |
````

Now:

````text
| S-1 | Only `upmsd` writes canonical tables; workers have no grant on them; `upms-mcp` and `upms` hold no database credentials (D4 §3.1) | Inspect database role grants and process configuration; attempt a canonical write with the worker role | Worker role granted `INSERT` on `record` |
| S-7 | Key handling (D4 §3.2, §15): only `upmsd` holds KMS credentials; workers receive only the data keys of the units their job names; unwrapped keys live at most 60 s and are dropped at any barrier on their unit; the object-store and socket directories have mode 0700 and the socket 0600 | Inspect process credentials and file modes; give a worker job one unit and ask it for another; hold a key past 60 s and across a barrier | A worker holding the KMS credential; a key cache without the barrier drop |
````

### E.9.4 T163 insert-only

Was:

````text
| T163 | RT13 | Span "He fixed it yesterday."; author rendering "[Bob Lee] fixed it on 4 November."; query "Bob Lee" | Match against the rendering revision with the original span cited and `via: rendering_insertion`; no original-text match | Indexing renderings as original text |
````

Now:

````text
| T163 | RT13 | Span "He fixed it yesterday."; author rendering "[Bob Lee] fixed it on 4 November."; query "Bob Lee" | Match against the rendering revision with the original span cited and `via: rendering_insertion`; no original-text match | Indexing renderings as original text; a rendering edit that deletes or replaces original bytes accepted (D4 §5.2: an edit inserts only) |
````

### E.9.5 T04 boundary validation

Was:

````text
| T04 | D3 | Redact a middle span; crash at the failpoint between staging and commit; purge the original; restore an old backup | Retained spans survive only via the replacement, byte-identical; removed spans and old derived forms never return | Replacement written by rewriting text through a model |
````

Now:

````text
| T04 | D3 | Redact a middle span; crash at the failpoint between staging and commit; purge the original; restore an old backup | Retained spans survive only via the replacement, byte-identical; removed spans and old derived forms never return; a redaction whose boundaries fall inside a UTF-8 character is refused before anything is staged | Replacement written by rewriting text through a model |
````

### E.9.6 ML-1 tag correction

Was:

````text
| ML-1 | ML1 storage and citation | Capture F-MIX; search in each language | Stored bytes equal input; every citation points to original bytes in the original language; spans carry BCP 47 tags; `und` below 0.8 confidence | Storing NFC-normalized bytes |
````

Now:

````text
| ML-1 | ML1 storage and citation | Capture F-MIX; search in each language | Stored bytes equal input; every citation points to original bytes in the original language; spans carry BCP 47 tags; `und` below 0.8 confidence; correcting one span's tag re-analyzes that span, and a lexical query in the corrected language then matches it | Storing NFC-normalized bytes |
````

### E.9.7 T60 und query

Was:

````text
| T60 | ML1, O4 | Queries in English retrieve memories written in Chinese and in mixed messages, and the reverse; add a Korean note | Cross-language matches arrive through the similarity route (labeled) and through shared Latin terms (exact); the Korean note is served by n-grams and reported `degraded: n-gram only`, never as not found | Coverage omitting the degraded language |
````

Now:

````text
| T60 | ML1, O4 | Queries in English retrieve memories written in Chinese and in mixed messages, and the reverse; add a Korean note | Cross-language matches arrive through the similarity route (labeled) and through shared Latin terms (exact); the Korean note is served by n-grams and reported `degraded: n-gram only`, never as not found; a query tagged `und` is analyzed under every pilot language's rule and the fallback, and finds the English, Chinese and n-gram matches its text contains | Coverage omitting the degraded language |
````

### E.9.8 P-RES plan_invalid

Was:

````text
| P-RES | RT8 (deterministic subset) | Plans for requests mentioning "I", "you", a declared referent, an exact record ID, and "the deployment we discussed" | The first four resolve deterministically with their basis recorded; the last stays unresolved in the plan and is searched lexically; no model runs in compilation | Resolving a free mention by similarity |
````

Now:

````text
| P-RES | RT8 (deterministic subset) | Plans for requests mentioning "I", "you", a declared referent, an exact record ID, and "the deployment we discussed" | The first four resolve deterministically with their basis recorded; the last stays unresolved in the plan and is searched lexically; no model runs in compilation; an explicit formula with an unbalanced quote returns `plan_invalid` with its position, and no guessed repair runs | Resolving a free mention by similarity |
````

### E.9.9 T10 outbox failure

Was:

````text
| T10 | O1 | (a) Capture one note twice with the same `request_id`; (b) same `request_id`, different text; (c) same ingestion identity, different bytes; (d) duplicate outbox delivery to the indexer; (e) start a second `upmsd`, then let the first attempt a commit | (a) one event; (b) `idempotency_conflict`; (c) conflict, no overwrite; (d) one set of postings; (e) the first fails `fenced`, nothing committed | Idempotency checked after insert; no generation check |
````

Now:

````text
| T10 | O1 | (a) Capture one note twice with the same `request_id`; (b) same `request_id`, different text; (c) same ingestion identity, different bytes; (d) duplicate outbox delivery to the indexer; (e) start a second `upmsd`, then let the first attempt a commit; (f) make the indexer fail one outbox position, then deliver later positions | (a) one event; (b) `idempotency_conflict`; (c) conflict, no overwrite; (d) one set of postings; (e) the first fails `fenced`, nothing committed | Idempotency checked after insert; no generation check |
````

### E.9.10 T10 outbox oracle

Was:

````text
| T10 | O1 | (a) Capture one note twice with the same `request_id`; (b) same `request_id`, different text; (c) same ingestion identity, different bytes; (d) duplicate outbox delivery to the indexer; (e) start a second `upmsd`, then let the first attempt a commit; (f) make the indexer fail one outbox position, then deliver later positions | (a) one event; (b) `idempotency_conflict`; (c) conflict, no overwrite; (d) one set of postings; (e) the first fails `fenced`, nothing committed | Idempotency checked after insert; no generation check |
````

Now:

````text
| T10 | O1 | (a) Capture one note twice with the same `request_id`; (b) same `request_id`, different text; (c) same ingestion identity, different bytes; (d) duplicate outbox delivery to the indexer; (e) start a second `upmsd`, then let the first attempt a commit; (f) make the indexer fail one outbox position, then deliver later positions | (a) one event; (b) `idempotency_conflict`; (c) conflict, no overwrite; (d) one set of postings; (e) the first fails `fenced`, nothing committed; (f) the indexer's watermark does not pass the failed position until it is retried or recorded as failed with its coverage effect, and searches report the unindexed span through the delta or as unevaluated | Idempotency checked after insert; no generation check |
````

### E.9.11 §4.7 added cases (F-G0-32 to F-G0-34, reconciliation)

Was:

````text
## 5. Integration cases with the bound Codex build
````

Now:

````text
### 4.7 Contract cases added by the 0.9 reconciliation

These cases close contracts of the D4 specification that no earlier case stimulated (§8.1 maps every D4 contract to its cases).

| Case | Covers | Trajectory | Oracle | Mutant |
| --- | --- | --- | --- | --- |
| AUTH-1 | D4 §3.2, §4.2; core §4.3 | Against the real socket and `upmsd`: connect with the valid credential; with none; with a wrong one; through the MCP adapter with a wrong credential; from a process running under another operating-system user, where the harness can provide one | The valid credential succeeds; absent and wrong credentials receive only `unauthenticated`, with no memory content, target metadata or existence information, and no requested mutation commits; the other user's connection is refused before any read | A socket that trusts the local peer without verifying the credential |
| SUPP-1 | D4 §12.4; core §6.6 | Establish an event visible in every route; suppress it; query `get_context`, `get_overview`, `discover` samples and `current_state` and `task_continuation` searches; query `historical_recall`, `prior_discussion` and `explanation`; read its history; lift the suppression and repeat | While suppressed, the proactive routes omit it and the three recall intents return it with `status: suppressed`; history shows the suppression and the payload is unchanged; after lifting, the proactive routes return it again | Suppression recorded but not applied; suppression treated as exclusion from every route |
| SUMM-1 | D4 §9.3; annex R6 item 5; D2 §3.4 item 5 | In a published segment holding the sole exact match for a rare term, make its current-version summary (a) missing, (b) fail its integrity check, (c) carry an unknown version; separately damage its statistics; run the plan each time | The injected failure is shown to have been encountered; the segment is either searched exhaustively, giving the reference matcher's result, or reported unevaluated with no absence stated; never pruned | Treating a failed summary load as an empty dictionary; skipping the segment |
| GRANT-1 | D4 §4.4, §10.8 | From an agent session with the default grant: correct, redact and delete a record it wrote; then a record written by direct entry and one written by another session; call `explain_access` on each; widen the grant by direct entry and repeat | Own-session records: allowed. Others: refused `forbidden` (the session can read them), with `explain_access` naming the grant as the reason; after widening, allowed. No grant change is possible through MCP | A grant check on the scope only, ignoring which session wrote the record |
| TOKEN-1 | D4 §5.1, §10.9 | Present a snapshot token and a continuation token from another principal; present a snapshot token after 24 h and a continuation token after 1 h (controllable clock); present a continuation token after the item it points to became unreadable | All refused, without revealing the token's content; the last revalidates and omits the item | Accepting expired or foreign tokens; replaying cached pages without revalidation |
| SLICE-1 | D4 §5.3 | Submit through MCP and the command line a claim, a judgment, an objection and a `validated` decision | `unsupported_in_slice` (or `validated_not_accepted`) and nothing stored under another kind | Storing a claim as a note |
| POS-1 | D4 §6.4 | Search with a `min_position` the delta can reach within budget, and with one beyond what it can reach | The first reflects that position; the second returns `position_unsatisfied` with the reached position, never a result claimed current | Silently answering from an older position |
| DENY-1 | D4 §7.1; core §13 | Make the built-in directory unavailable, and separately corrupt the scope's permission revision | Every operation needing them is denied; nothing is served from a guessed permission | Defaulting to the last cached permission without bound |
| FRAME-1 | D4 §8.4; annex R7.1 | Capture through MCP, through the command line and (if bound) through the session-log adapter | Each event has a context frame; fields the path cannot observe are `unknown`, never inferred | Filling `speaker` from content |
| HIST-1 | D4 §10.8, §12.3 | Correct an event twice and redact it once; call `get_history` and `get_evidence` on a note citing it; make one endpoint unreadable | History lists every revision with each old version paired with its correction and the redaction's replacement; the unreadable endpoint is shown as "private source" | Showing only the current revision |
| OVL-1 | D4 §11.1; core §10.5.1 | With no checkpoint: commit changes over 10 simulated days and read L0; then save a checkpoint and commit more; overflow L0 past 1,500 tokens | Without a checkpoint the overlay shows the last 7 days with a count of earlier changes; with one, the changes since its watermark; L0 never exceeds 1,500 tokens, paginating with an exact remaining count | An overlay from the start of memory; a hub cut without a count |
| COORD-1 | D4 §12.1, §12.2 | Mark a commitment fulfilled without a receipt and another with one; save a checkpoint whose `confirmed_work` has an entry without evidence; ask for task continuation | "claimed fulfilled by ⟨author⟩" for the first, "fulfilled" for the second; the evidence-less entry renders "claimed by ⟨author⟩"; continuation returns the latest checkpoint and the changes since its watermark | Rendering claimed completion as fact |
| KMS-1 | D4 §15; core §13 | Stop the KMS; read payloads; commit a deletion barrier; restart the KMS | New reads of affected payloads return `payload_unavailable{kms}`; the barrier still commits and is enforced; purge reports incomplete work; after restart reads resume | Serving cached plaintext past 60 s; skipping barriers while the KMS is down |
| CONF-1 | D4 §17 | Start with an invalid configuration file; change a processor binding through MCP; narrow a processor list and widen it by direct entry | The invalid file stops the start; MCP cannot change configuration; every effective configuration is a committed revision attached to evaluation records; the narrowing is in the recovery log | Starting with defaults on an invalid file |

## 5. Integration cases with the bound Codex build
````

### E.9.12 §8.1 contract map (review §4.3)

Was:

````text
## 9. Open items
````

Now:

````text
### 8.1 D4 contract to case map

Every contract section of the D4 specification 0.7 and the cases that stimulate it. A section is listed once; cases in parentheses cover only part of it.

| D4 section | Cases |
| --- | --- |
| §3.1 processes and structural rules | S-1, S-2 |
| §3.2 trust boundaries | AUTH-1, S-7 |
| §4.1 principals and transmitters | AUTH-1, T64, E1/TE-01 |
| §4.2 authentication | AUTH-1 |
| §4.3 sessions and group history | T63, I-1 |
| §4.4 session grant | GRANT-1, T55 |
| §5.1 identity, time, tokens | TOKEN-1, T13 (identity reuse) |
| §5.2 tables and constraints | T10, ML-1, T150, T163, S-5 |
| §5.3 record kinds | SLICE-1 |
| §5.4 schema compatibility | T16(a) |
| §6.1 fenced committer | T10 |
| §6.2 idempotency, result records, delivery context | T10, RETRY-1, RL-1 (l) |
| §6.3 outbox | T10 (f) |
| §6.4 read-your-writes | POS-1, T144 |
| §7.1 evaluation | T14, AC7, GRANT-1, DENY-1 |
| §7.2 indistinguishable refusal | S-4, AUTH-1 |
| §7.3 content never changes permissions | T25(a), S-3, CONF-1 |
| §8.1 capture operations and classes | T64, T64-sum |
| §8.2 capture pipeline | C-1, C-2, RL-1 (b) |
| §8.3 language tags | ML-1 |
| §8.4 context frames and declarations | FRAME-1, T150 |
| §9.1 analyzer | ML-1, T60, T145 (reference matcher) |
| §9.2 tiers and UPMS processing | T141, T142, F1-man, T60 |
| §9.3 segment publication and summaries | T144–T147, SUMM-1 |
| §9.4 renderings | T163 |
| §9.5 rebuild | T145, T146, T156 |
| §10.1–10.3 request, compiler, execution | P-RES, T14, T141–T147, T158 |
| §10.4 absence | T143, T156, SUMM-1 |
| §10.5 response and rendering | T160, T164, T165, CAP-1, O4 |
| §10.6 budgets and escalation | T158, T166 |
| §10.7 discovery | T159 |
| §10.8 other reads | T17, HIST-1, GRANT-1 |
| §10.9 continuations, caches, no reuse | TOKEN-1, T14, T149 |
| §10.10 allocation | T17, I-6, RETRY-1 |
| §11 overview | T36, T46, T55, T56, OV2, OVL-1, T64 |
| §12.1 coordination | T55, DEC-1, COORD-1 |
| §12.2 checkpoints | COORD-1, T63 |
| §12.3 correction | T02, T36, HIST-1 |
| §12.4 suppression | SUPP-1 |
| §12.5 redaction | T04 |
| §12.6 deletion | T84, T153, BULK-1, T03(a), D2-status |
| §12.7 purge | T155, T168, PURGE-M |
| §13 release records and exposure | T63, T02, I-2, RETRY-1 (e) |
| §14 recovery log, faults, restore | RL-1, T13, T156 |
| §15 keys | S-7, KMS-1, T13 (c) |
| §16 resources | T17, CAP-1, T166 |
| §17 configuration | CONF-1 |
| §18 errors | Asserted by the cases above for each code they raise |
| §19 MCP surface | S-3, T17 |
| §20 command line | AUTH-1, T158, BULK-1 |
| §21 inspection surfaces | HIST-1, D2-status, GRANT-1, T160, T36 |

## 9. Open items
````
