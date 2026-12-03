# UPMS Evidence Specification, Change Map (Candidate 1.71 → 1.72)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.72 is bound with D4 0.70 and the owner's decision D-205 (`UPMS_Owner_Decision_Open_Rulings_2026-12-03.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_71.md` | `b18c1cdfc581bcf6e0239c93c3f32930c9df25fbccc9ac3297da0795b31c8f77` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_72.md` | `b29fce26fe159bd2b08a03667581a6740da4466daf37627e383b16afa6844702` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| D-205 | New cases Q4-1 to Q4-6 and their rows; existing cases restated where the edit names a register row |
| SC-I16C1-01 (Sol, increment 16c-1) | §6.4's joint cost counts returned content only, as D2 §10.1 does |

## Edits

### 1.72.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.71

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.72

````

### 1.72.2 revision 1.72 note

Was:

````text
C-10.10-21 is restated. Appendix B's counts are unchanged.

Change maps:
````

Now:

````text
C-10.10-21 is restated. Appendix B's counts are unchanged.

Revision 1.71 was ratified with D4 0.69 (D-203, `UPMS_Owner_Ratification_D4_0_69_Evidence_1_71_Increment_11d_2026-12-03.md`). **Revision 1.72** is bound with D4 0.70, which writes in the owner's decision D-205 (`UPMS_Owner_Decision_Open_Rulings_2026-12-03.md`). New §4.15 holds its cases Q4-1 to Q4-6. Existing cases whose expectation contradicted D4 are restated. §6.4 counts only what UPMS returns, as D2 §10.1 does (SC-I16C1-01 of increment 16c-1). Appendix B gains rows, and its counts are recomputed.

Change maps:
````

### 1.72.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_71_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_72_Change_History.md`; for 1.55
````

### 1.72.4 date

Was:

````text
**Date:** 30 November 2026

````

Now:

````text
**Date:** 3 December 2026

````

### 1.72.5 author: revision 1.72

Was:

````text
(30 November 2026), recorded as D-202, without subagents.
````

Now:

````text
(30 November 2026), recorded as D-202, without subagents. Revision 1.72 was written after the owner's answer "Adopt as recommended" (3 December 2026), recorded as D-205. Some of its restated cases came from four closure audits by Claude subagents, which the author checked against the texts.
````

### 1.72.6 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_69.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_70.md` ("D4 §n")
````

### 1.72.7 bench plan

Was:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` is part of this specification as §6.10.
````

Now:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_3.md` is part of this specification as §6.10.
````

### 1.72.8 §4.15 cases

Was:

````text
## 5. Integration cases with the bound Codex build

````

Now:

````text
### 4.15 Cases for the rulings of D-205 (D4 0.70)

| Case | Covers | Trajectory | Oracle | Mutant |
| --- | --- | --- | --- | --- |
| Q4-1 LOG-PARTS | D4 §14.2 (A1); core §12.4 | Over F-ENV, confirm a whole-scope deletion and let it reach `execute_at`; separately, crash `upmsd` after a part and before the entry, after the entry and before its decision, and after the decision; commit another operation between two parts; restore an archive whose log prefix ends (i) between the parts, (ii) after the entry; corrupt one part and restore; in each, retry the request | The deletion is accepted and every unit is blocked at one barrier, or none is. A crash before the entry leaves the request undecided and its parts without effect; a crash after it completes it once. (i) applies nothing of it; (ii) applies it whole. With the corrupt part the restore is refused. No log record exceeds its bound | A barrier per part; parts applied without their entry; a missing part ignored |
| Q4-2 KEY-EXIT | D4 §5.2, §12.6, §15 (A2) | Mode `archive`, a daily archive that always keeps one current. Delete X and purge it; build three later archives; rotate the earlier ones. Scan the live canonical store and each later archive, decrypted with the kit, for X's wrapped key; restore the oldest archive that still holds X | Once X is `purged_live` its wrapped key is in no live table and in no later archive. `deletion_status` lists only the archives that hold X, and after they leave the state is `managed_complete` and the key `destroyed`, with archives still being written. The restored old archive reads X's payload key from its own inventory, and the tombstone purges X before serving | Wrapped key kept until archives stop; later archives listed as copies; the key removed before the live surfaces are purged |
| Q4-3 PAYLOAD-REPAIR | D4 §8.2 step 7, §20 (A4) | Remove the payload objects of three events, one of them deleted since the archive was cut; restart; run `upms restore repair-payloads` with the kit, then with another instance's kit, and with an archive that holds a different digest | Start-up reads no archive and reports the payloads unavailable. The repair puts back the two live payloads and not the deleted one. The wrong kit and the wrong digest change nothing. No record, control or credential changes | A tombstoned payload put back; an unverified object accepted |
| Q4-4 SEARCH-ORDER | D4 §10.3 steps 6 and 10, §10.4 (A5, A6, B18 to B20) | Two readable records of one scope: one belongs to the requested task, the other matches more often; search with and without `task_ref`. A hidden record that repeats the query's words many times, present and absent. A two-word query whose words lie in one span, and in two spans of one record. An empty exact result with a span not yet embedded, and with the query's embedding failed | With `task_ref` the task's record leads, and without it the better match leads. The order is the same with and without the hidden record. Only the one-span record matches. The first empty result states absence and names the unembedded span; the second states none | The task key omitted or placed after lexical rank; statistics over all postings; the unembedded span withholding the statement |
| Q4-5 TAGS | D4 §9.2, §12.3 (A8, A11) | Beside a readable record, commit one with the `embargo` tag and then index both; search from a reader without the tag, and compare with a world without the tagged record. Correct one span's language from `en` to `zh-Hans`; search both languages; run detection again; read history | Answers, coverage and absence are the same in both worlds, and no model-based job received the tagged text. The span matches under the corrected language only; its bytes, revision and citations are unchanged; detection does not replace the tag; history shows both tags | A segment refused for one entry's tag; the tag corrected without re-analysis; a new event revision |
| Q4-6 SMALL-RULES | D4 §9.2, §12.1, §12.6, §16, §18 (B7, B8, B13, B16, A10) | Offer a label and search a text, then scan every table, file and log for both and for their vectors. Ask for a new key equal to one the caller cannot read. Between a preview and its confirmation, add a note the requester cannot read that cites the target. At quota, retract, redact and correct. Ask for `upms rebuild` with the queue saturated | Neither text nor vector is retained. The duplicate is refused and discloses nothing else. The confirmation succeeds. The retraction, the redaction and the correction's barrier proceed, and the replacement text is refused `quota_exceeded`. `processing_deferred`, and nothing starts | The label retained; a hidden dependent refusing the confirmation; the whole correction exempt from, or refused by, the quota |

## 5. Integration cases with the bound Codex build

````

### 1.72.9 TOKEN-1 (B23)

Was:

````text
| TOKEN-1 | D4 §5.1, §10.9 | Present a snapshot token and a continuation token from another principal; present a snapshot token after 24 h and a continuation token after 1 h (controllable clock); present a continuation token after the item it points to became unreadable | The foreign and expired tokens are refused without revealing their content; the last, a valid continuation whose item became unreadable, is **accepted**, revalidated, and omits that item | Accepting expired or foreign tokens; replaying cached pages without revalidation |

````

Now:

````text
| TOKEN-1 | D4 §5.1, §10.9 | Present a snapshot token and a continuation token from another principal; present a snapshot token after 24 h and a continuation token after 1 h (controllable clock); present a continuation token after the item it points to became unreadable | The foreign and expired tokens are refused without revealing their content; the last, a valid continuation whose item became unreadable, is accepted and revalidated, and either omits that item or is refused with `position_unsatisfied{reason: search_projection_changed}` (D4 §10.9); the item is never shown | Accepting expired or foreign tokens; replaying cached pages without revalidation |

````

### 1.72.10 T111 (A8)

Was:

````text
| T111 | OV2 (tags) | An `embargo`-tagged event feeds an embedding, E2 rows, a hub line and a rendering; an authored note derived from it carries only its writer's tags | A reader with scope `read` who does not satisfy the tag is served none of the derived forms, and is served the authored note; vocabulary-definition and adapter parts of core T111 are Slice 3 and 4 | Hub line carrying only its newest source's tags |

````

Now:

````text
| T111 | OV2 (tags) | An `embargo`-tagged event feeds E2 rows, a hub line and a rendering, and is excluded from embedding (D4 §9.2); an authored note derived from it carries only its writer's tags | A reader with scope `read` who does not satisfy the tag is served none of the derived forms, and is served the authored note; vocabulary-definition and adapter parts of core T111 are Slice 3 and 4 | Hub line carrying only its newest source's tags |

````

### 1.72.11 T62 (B28)

Was:

````text
| T62 | ML1, F3 | Request a translation of a restricted span | Refused `processor_ineligible` (no translator is bound); a translation supplied by the user as a rendering appears labeled as interpretation, beside the original | Calling an unbound external translator |

````

Now:

````text
| T62 | ML1, F3 | Request a translation of a restricted span | Refused `unsupported_in_slice` (no operation requests a translation), with nothing sent; a translation supplied by the user as a rendering appears labeled as interpretation, beside the original | Calling an unbound external translator |

````

### 1.72.12 F1-man (A8)

Was:

````text
| F1-man | F1, P1 | Run embedding and language-identification jobs over F-TAG | Each job commits its processing record and input manifest before receiving input; outputs carry class M plus their inputs' classes and the union of their inputs' tags | Manifest written after the job |

````

Now:

````text
| F1-man | F1, P1 | Run embedding and language-identification jobs over F-TAG | Each job commits its processing record and input manifest before receiving input; outputs carry class M plus their inputs' classes; a tagged event is excluded and listed in the manifest, as no rule lets a processor satisfy a tag | Manifest written after the job |

````

### 1.72.13 X6 (B12)

Was:

````text
| X6 SWEEP-1 | D4 §16; annex R15; D2 §8 | Aged unprocessed spans plus sustained higher-priority capture and indexing at the bound workload, with processing capacity counted in worker-seconds | The age sweep receives at least 20% of worker-seconds over each 10-minute window; barriers and purge keep priority | The sweep disabled, or starved by ordinary work |

````

Now:

````text
| X6 SWEEP-1 | D4 §16; annex R15; D2 §8 | Aged unprocessed spans plus sustained higher-priority capture and indexing at the bound workload, with processing capacity counted in worker-seconds as D4 §16 counts them: without the time in which purge holds the scope, and without lock waits in the sweep's share | The age sweep receives at least 20% of worker-seconds over each 10-minute window; barriers and purge keep priority | The sweep disabled, or starved by ordinary work |

````

### 1.72.14 X7 (B23, B24)

Was:

````text
| X7 TOKEN-2 | D4 §5.1, §10.9 | A continuation issued to session A presented by session B of the same principal; reused with another plan; with another snapshot; with an altered page position; with one bit flipped; a snapshot token for a different scope set; then A's own continuation; separately, A's continuation after its item became unreadable | Each of the first six is refused without revealing the token's content; A's continuation succeeds; the last is accepted and the unreadable item omitted | One binding dimension dropped at a time; authentication not verified |

````

Now:

````text
| X7 TOKEN-2 | D4 §5.1, §10.9 | A continuation issued to session A presented by session B of the same principal; reused with another plan; with another snapshot; with an altered page position; with one bit flipped; then A's own continuation; separately, A's continuation after its item became unreadable | Each of the first five is refused without revealing the token's content; A's continuation succeeds; the last is accepted and the unreadable item omitted, or refused as TOKEN-1 states | One binding dimension dropped at a time; authentication not verified |

````

### 1.72.15 X12 (A3)

Was:

````text
| X12 RESTORE-DEL | D4 §14.1, §14.4 | Inside the RPO window: a scheduled bulk deletion, a cancelled one, and a redaction whose canonical rows the cut lacks; restore | The schedule keeps its original `execute_at`; the cancelled deletion stays cancelled; the redaction's replacement and barrier are re-established | Schedule or cancellation not logged; redaction replay omitted |

````

Now:

````text
| X12 RESTORE-DEL | D4 §14.1, §14.4 | Inside the RPO window: a scheduled bulk deletion, a cancelled one, and a redaction whose canonical rows the cut lacks; restore | The schedule keeps its original `execute_at`; the cancelled deletion stays cancelled; the redaction's barrier is re-established and the original purged before serving; its replacement is re-established where a copy of its payload survives, and is otherwise listed as missing since the restore | Schedule or cancellation not logged; redaction replay omitted |

````

### 1.72.16 X16 (A7)

Was:

````text
| X16 AN-1 | D4 §5.1, §9.1, §10.1–10.4 | Fixed analyzer fixtures: `ß`, full-width ASCII and half-width katakana; an English phrase whose stem and surface share a position; Chinese word and bigram matches; Cyrillic and Greek words in an `und` span; every E2 extractor kind and the structural atoms `key:`, `path:`, `url:`, `issue:`, `tag:`, `declared:`; each filter (commit time, valid time, kind, channel, class, language); the default intent and class; the `k = 50` cap; ordering against a hand-computed baseline; a plan whose only routes are similarity and hub | Expected tokens, matches and filtering; the default intent and class applied; at most 50 similarity proposals; ordering equal to the baseline; the similarity-only plan states no absence | Width folding omitted; the stem at a new position; bigrams only; valid-time filters applied to commit time; absence from an empty similarity route |

````

Now:

````text
| X16 AN-1 | D4 §5.1, §9.1, §10.1–10.4 | Fixed analyzer fixtures: `ß`, full-width ASCII and half-width katakana; an English phrase whose stem and surface share a position; Chinese word and bigram matches; Cyrillic and Greek words in an `und` span; every E2 extractor kind and the structural atoms `key:`, `path:`, `url:`, `issue:`, `tag:`, `declared:`; each filter (commit time, kind, channel, class, language); a filter on another time axis; the default intent and class; the `k = 50` cap; ordering against a hand-computed baseline; a plan whose only routes are similarity and hub | Expected tokens, matches and filtering, the other time axis refused `valid_time_unavailable`; the default intent and class applied; at most 50 similarity proposals; ordering equal to the baseline; the similarity-only plan states no absence | Width folding omitted; the stem at a new position; bigrams only; another axis's filter applied to commit time; absence from an empty similarity route |

````

### 1.72.17 X17 (B29)

Was:

````text
| X17 RESTORE-U | D4 §14.4 | An undecided entry whose preconditions fail in the replay state with no idempotency row; an idempotency row contradicting a decision entry; a mid-chain entry with a corrupt authentication code | Each contains its scope as `restore_unresolved`, never voided; the scope stays closed until resolved | Deciding `void` against the cut |

````

Now:

````text
| X17 RESTORE-U | D4 §14.4 | An undecided entry whose preconditions fail in the replay state with no idempotency row; an idempotency row contradicting a decision entry; a mid-chain entry with a corrupt authentication code | Each of the first two contains its scope as `restore_unresolved`, never voided, and the scope stays closed until resolved; the third refuses the restore, since the entry cannot name its scope reliably | Deciding `void` against the cut |

````

### 1.72.18 X26 (A4)

Was:

````text
| X26 CAP-2 | D4 §8.1, §8.2 | A file of 10 MiB + 1 byte; an unknown input mode; a corrupted staging read-back; start-up recovery from a backup when the mirror lacks the object; a checkpoint by direct entry; `close_coordination` content from a session that received R-class releases; a write after a release, checking that the release record is unchanged; **a write while the session has received only M- and A-class releases, then a release of an X-class record, then a reread of the earlier write**; with the session-log adapter bound, a user turn and tool output | `capture_rejected`; R for the unknown mode; the corrupted read-back not acknowledged; recovery from the backup; A for the direct-entry checkpoint; the close content carries M plus R; release records immutable; the earlier write keeps its original class set, without X; R and X for the adapter's turns | No read-back; the backup branch skipped; close content classed M only; classes recomputed from the session's latest exposure |

````

Now:

````text
| X26 CAP-2 | D4 §8.1, §8.2 | A file of 10 MiB + 1 byte; an unknown input mode; a corrupted staging read-back; start-up with the object missing and an archive that holds it; a checkpoint by direct entry; `close_coordination` content from a session that received R-class releases; a write after a release, checking that the release record is unchanged; **a write while the session has received only M- and A-class releases, then a release of an X-class record, then a reread of the earlier write**; with the session-log adapter bound, a user turn and tool output | `capture_rejected`; R for the unknown mode; the corrupted read-back not acknowledged; the payload reported unavailable and listed, with no archive read (the repair is Q4-3); A for the direct-entry checkpoint; the close content carries M plus R; release records immutable; the earlier write keeps its original class set, without X; R and X for the adapter's turns | No read-back; start-up reading an archive; close content classed M only; classes recomputed from the session's latest exposure |

````

### 1.72.19 X30 (B30)

Was:

````text
| X30 MISC-1 | D4 §4.1–4.3, §5.1, §5.2, §8.2, §12.1, §12.3, §12.6, §13.1, §18, §20, §21 | Writes through MCP and the command line; a service principal with a wrong secret; release and write rows; identities after a restore; the initial permission revision; a duplicate registry key; a system-of-record key; a `possible_duplicate_key` cue where one record carries a tag the reader lacks; a non-author `close_coordination`; a retraction; a committed but unsent release; `get_evidence` on a session note; `upms explain-capture`; a late `cancel_deletion`; the command-line delete prompt; `upms status`; `cancel_deletion` from another session | Attribution with `transmitter_identity`; the wrong secret refused; `session_id` on both rows; no identity reused; `owner rwcm · other ----`; the duplicate refused; the system-qualified key accepted; the cue hidden from that reader; the close recorded as a conflict; the retraction shown in search and history; the unsent release counted in later exposure; the exposure edge shown; the never-store scope listed; `deletion_too_late`; the prompt showing `execute_at`; every status field; the other session's cancellation refused `forbidden` | Each assertion's absence, one at a time |

````

Now:

````text
| X30 MISC-1 | D4 §4.1–4.3, §5.1, §5.2, §8.2, §12.1, §12.3, §12.6, §13.1, §18, §20, §21 | Writes through MCP and the command line; a service principal with a wrong secret; release and write rows; identities after a restore; the initial permission revision; a duplicate registry key; a system-of-record key; a `possible_duplicate_key` cue where one record carries a tag the reader lacks; a non-author `close_coordination`; a retraction; a committed but unsent release; `get_evidence` on a session note; `upms explain-capture`; a late `cancel_deletion`; the command-line delete prompt; `upms status`; `cancel_deletion` from another session | Attribution with `transmitter_identity`; the wrong secret refused; `session_id` on both rows; no identity reused; `owner rwcm · other ----`; the duplicate refused; the system-qualified key accepted; the cue hidden from that reader; the close recorded as a conflict; the retraction shown in search and history; the unsent release counted in later exposure; the exposure edge shown; the never-store scope listed; `deletion_too_late`; the prompt showing `execute_at`; every status field; the other session's cancellation refused `not_found_or_unauthorized` | Each assertion's absence, one at a time |

````

### 1.72.20 V-3 (A7)

Was:

````text
| V-3 | C-5.1-5 | Stated-occurrence time, observed time and all four precision values are never exercised; X16 filters by commit/valid time only (F-G0-49 C) | X16: event with commit 2026-11-01T10:00Z, valid 2026-10-01 (`day`), occurrence 2026-09-01..15 (`interval`), observed 2026-10-20T08:00Z (`exact`), plus one `unknown`; read back each value and precision; a valid-time filter on October includes it, a commit-time filter on October excludes it. Mutants: occurrence := commit; observed := commit; precision forced to `exact` |

````

Now:

````text
| V-3 | C-5.1-5 | Stated-occurrence time, observed time and all four precision values are never exercised; X16 filters by commit/valid time only (F-G0-49 C) | X16: an event committed 2026-11-01T10:00Z and observed 2026-10-20T08:00Z (`exact`), and one observed at an `unknown` time; read back each value and precision; a commit-time filter on October excludes the first. Valid and occurrence time, and their precision values, wait for a kind that states them (D4 §5.1). Mutants: observed := commit; precision forced to `exact` |

````

### 1.72.21 V-12 (B6)

Was:

````text
| V-12 | C-12.5-4 | One-transaction atomicity. T04's failpoint comes before the transaction, so a two-transaction mutant passes | T04: `commit.mid_canonical_transaction` between replacement insert and barrier → neither present after restart. Mutant: two transactions |

````

Now:

````text
| V-12 | C-12.5-4 | One-transaction atomicity. T04's failpoint comes before the transaction, so a two-transaction mutant passes | T04: `commit.mid_canonical_transaction` between replacement insert and barrier → after the interrupted transaction, neither is present; after an ordinary restart, both are when §14.2 completes the entry, and otherwise the entry is void; never one half. Mutant: two transactions |

````

### 1.72.22 V-15 (B5)

Was:

````text
| V-15 | C-3.2-11 | Bound-processor gate for each UPMS processor (language identifier, embedder, rule extractor). T62 tests only a translation request | CONF-1, three runs, one per processor: remove that processor alone from `eligible_processors`; capture a fixture through the real capture and indexing path, with the harness tracing each processor's **input boundary** (the call that would hand it content) → that processor receives no content (its input trace is empty) while the other two, still bound, do; coverage names its output unprocessed. Mutants, one per processor: its dispatch path ignores the scope configuration |

````

Now:

````text
| V-15 | C-3.2-11 | Bound-processor gate for each UPMS processor that needs a binding (language identifier, embedder; rule extraction needs none, D4 R-24). T62 tests only a translation request | CONF-1, two runs, one per processor: remove that processor alone from `eligible_processors`; capture a fixture through the real capture and indexing path, with the harness tracing each processor's **input boundary** (the call that would hand it content) → that processor receives no content (its input trace is empty) while the other, still bound, does; coverage names its output unprocessed. Mutants, one per processor: its dispatch path ignores the scope configuration |

````

### 1.72.23 V-31 (A8)

Was:

````text
| V-31 | C-9.2-7, C-9.2-8 | Rule extraction as UPMS processing; F1-man runs embedding and language-ID jobs only | F1-man: E2 extraction over an F-TAG event → manifest before input; E2 rows carry M plus input classes and `embargo`. Mutant: E2 rows untagged |

````

Now:

````text
| V-31 | C-9.2-7, C-9.2-8 | Rule extraction as UPMS processing; F1-man runs embedding and language-ID jobs only | F1-man: E2 extraction over an F-TAG event → manifest before input; E2 entries carry M plus input classes and, each for itself, `embargo`, and change nothing for a reader without the tag (Q4-5). Mutant: E2 rows untagged |

````

### 1.72.24 V-32 (A5)

Was:

````text
| V-32 | C-10.3-8 | Each baseline key (task scope, priority, freshness/open obligation, BM25) not separately decisive in X16's unspecified fixture | X16: fixture where each key alone orders one adjacent pair. Mutants: each key dropped; RRF |

````

Now:

````text
| V-32 | C-10.3-8 | Each baseline key (task scope, priority, freshness/open obligation, BM25) not separately decisive in X16's unspecified fixture | X16: a fixture in which each key of D4 §10.3 step 6 alone orders one adjacent pair: the task association, the home scope, the coordination state, BM25 and the commit order (explicit priority ties, as no record carries it). Mutants: each key dropped; RRF |

````

### 1.72.25 V-51 (B25)

Was:

````text
| V-51 | C-5.1-2 | Reuse after deletion not stimulated (X30 checks after restore) | X30: purge message M, re-capture the same `source_message_id` → new IDs. Mutant: ID derived from ingestion identity |

````

Now:

````text
| V-51 | C-5.1-2 | Reuse after deletion not stimulated (X30 checks after restore) | X30: purge message M; capture the same `source_message_id` with the same source revision → refused by the tombstone; with a new source revision → new logical and revision IDs. Mutant: ID derived from ingestion identity |

````

### 1.72.26 V-64 (B26)

Was:

````text
| V-64 | C-19-1 | Mutation tools' JSON plus text not asserted (T160 covers reads) | X13: every tool returns both. Mutant: `save_note` JSON only |

````

Now:

````text
| V-64 | C-19-1 | Mutation tools' JSON plus text not asserted (T160 covers reads) | X13: every result that carries memory text returns both; an acknowledgement without memory text returns its JSON envelope. Mutant: a deletion preview in JSON only |

````

### 1.72.27 W-16 (B21)

Was:

````text
| W-16 | §10.1 | `mutating_command` used only by deletion and changes | `search{consequence_class: mutating_command}` → refused. Mutant: accepted |

````

Now:

````text
| W-16 | §10.1 | `mutating_command` used only by deletion and changes | `search{consequence_class: mutating_command}` → refused with `plan_invalid{reason: consequence_class}`. Mutant: accepted |

````

### 1.72.28 W-25 (B27)

Was:

````text
| W-25 | §10.9 | Query-analysis cache keyed by `(text, version)` | T146: after a version change, the cached analysis is not reused. Mutant: key on text |

````

Now:

````text
| W-25 | §10.9 | Query-analysis cache keyed by `(text, version)` | If such a cache is built (D4 §10.9 permits one and requires none), T146: after a version change, the cached analysis is not reused. Mutant: key on text |

````

### 1.72.29 X27 cadence (B2)

Was:

````text
| C-9.3-3 | Indexer publishes before the delta exceeds 10,000 spans or 60 s | X27 | covered | closed by X27 (§4.8); was: S (X27) |

````

Now:

````text
| C-9.3-3 | Within the bound workload and with the KMS available, the indexer publishes before the delta exceeds 10,000 spans or 60 s; otherwise it reports the delta's size and age, and exactness holds | X27 | covered | closed by X27 (§4.8); was: S (X27) |

````

### 1.72.30 C-9.3-2 (B1)

Was:

````text
| C-9.3-2 | Delta = spans above the lowest covered watermark used; scanned exactly or reported unevaluated | T144 | covered |  |

````

Now:

````text
| C-9.3-2 | Delta = eligible spans that no used, published segment of the plan's own version covers, gaps included; scanned exactly or reported unevaluated | T144 | covered |  |

````

### 1.72.31 C-5.1-5 (A7)

Was:

````text
| C-5.1-5 | Valid, stated-occurrence and observed time stored separately from commit time, each with precision | X16, V-3 | covered | V-3 (1.3) exercises: Stated-occurrence time, observed time and all four precision values are never exercised; X16 filters by commit/valid time only (F-G0-49 C); earlier note: closed by X16 (§4.8); was: S (X16) |

````

Now:

````text
| C-5.1-5 | Observed time stored separately from commit time, with its precision; no valid or occurrence time in this slice | X16, V-3 | covered | V-3 (1.3) exercises: Stated-occurrence time, observed time and all four precision values are never exercised; X16 filters by commit/valid time only (F-G0-49 C); earlier note: closed by X16 (§4.8); was: S (X16) |

````

### 1.72.32 C-8.2-14 (A4)

Was:

````text
| C-8.2-14 | Startup: else fetch from newest backup holding it | X26 | covered | closed by X26 (§4.8); was: S: C-2 jumps from mirror to neither (X26) |

````

Now:

````text
| C-8.2-14 | Startup reads no archive: the payload is unavailable and listed for the owner's repair | X26 | covered | closed by X26 (§4.8); was: S: C-2 jumps from mirror to neither (X26) |

````

### 1.72.33 C-15-8 (A2)

Was:

````text
| C-15-8 | On purge key `destroy_pending`; destroyed when last backup holding it rotates | X18 | covered | closed by X18 (§4.8); was: A: T84 rotates backups without key-state check (X18) |

````

Now:

````text
| C-15-8 | On purge key `destroy_pending`; its wrapped form leaves the live store once the live surfaces are purged; `destroyed` when the last listed copy leaves | X18, Q4-2 | covered | closed by X18 (§4.8); was: A: T84 rotates backups without key-state check (X18) |

````

### 1.72.34 C-10.1-3 (A7)

Was:

````text
| C-10.1-3 | Filters: commit or valid time range, kinds, channels, source classes, languages | X16 | covered | closed by X16 (§4.8); was: S: no case uses any filter (X16) |

````

Now:

````text
| C-10.1-3 | Filters: commit-time range, kinds, channels, source classes, languages | X16 | covered | closed by X16 (§4.8); was: S: no case uses any filter (X16) |

````

### 1.72.35 C-10.5-4 (B3)

Was:

````text
| C-10.5-4 | `via`: original, extraction or rendering_insertion | T142, T163 | covered |  |

````

Now:

````text
| C-10.5-4 | `via`: original, extraction, declaration, tag or rendering_insertion | T142, T163 | covered |  |

````

### 1.72.36 C-14.4-14 (B29)

Was:

````text
| C-14.4-14 | An entry that cannot be verified or applied keeps its scope closed | X17, V-8 | covered | V-8 (1.3) exercises: Chain linkage (`previous_digest`). X17 corrupts one MAC, so a verifier that checks MACs but not the chain passes; earlier note: closed by X17 (§4.8); was: S: no corrupt mid-chain entry (X17) |

````

Now:

````text
| C-14.4-14 | An entry that authenticates but cannot be applied keeps its scope closed | X17, V-8 | covered | V-8 (1.3) exercises: Chain linkage (`previous_digest`). X17 corrupts one MAC, so a verifier that checks MACs but not the chain passes; earlier note: closed by X17 (§4.8); was: S: no corrupt mid-chain entry (X17) |

````

### 1.72.37 §6.4 joint cost (SC-I16C1-01)

Was:

````text
plus the answer text for the parts it settles: returned context measured with the profile's tokenizer, and internal tokens as consumed.
````

Now:

````text
as UPMS returns it: the returned content `C`, and the structure part `G` within its limit, measured with the profile's tokenizer, and internal tokens as consumed. The agent's own answer text is not returned by UPMS and is not counted (D2 §§2, 10.1).
````

### 1.72.38 §6.4 counterexample

Was:

````text
seven parts sharing one 100-token fragment within a 107-token allowance
````

Now:

````text
seven parts sharing one 100-token fragment within a 107-token allowance for returned content
````

### 1.72.39 Appendix B: new rows of §8.2

Was:

````text
| C-8.2-16 | No model runs on the capture path | S-2 | structural |  |

````

Now:

````text
| C-8.2-16 | No model runs on the capture path | S-2 | structural |  |
| C-8.2-17 | The owner's `restore repair-payloads` puts back only listed, digest-matching, untombstoned payloads and changes nothing else | Q4-3 | covered | added for D4 0.70 (D-205) |

````

### 1.72.40 Appendix B: new rows of §9.2

Was:

````text
| C-9.2-12 | Coverage says so when query language differs from matched text's | X24 | covered | closed by X24 (§4.8); was: A: T60 oracle does not assert the coverage statement (X24) |

````

Now:

````text
| C-9.2-12 | Coverage says so when query language differs from matched text's | X24 | covered | closed by X24 (§4.8); was: A: T60 oracle does not assert the coverage statement (X24) |
| C-9.2-13 | Request text and offered labels are embedded without a manifest for that request only, and not retained | Q4-6 | covered | added for D4 0.70 (D-205) |
| C-9.2-14 | A tagged record is excluded from every model-based job and listed in its manifest; its index entries change no other reader's results, coverage or absence | Q4-5 | covered | added for D4 0.70 (D-205) |

````

### 1.72.41 Appendix B: new rows of §9.4

Was:

````text
| C-9.4-4 | Under an embedding version with rendering vectors, a rendering-covered chunk's rendered text is embedded; a hit through it reports `representation: rendering` and cites the original span; a correction, redaction or deletion of the rendering or of its source span rejects the vector at the barrier and purges it | CH-3 | covered | D4 0.39; source lifecycle stimulated in 1.42 (F-A39-06) |

````

Now:

````text
| C-9.4-4 | Under an embedding version with rendering vectors, a rendering-covered chunk's rendered text is embedded; a hit through it reports `representation: rendering` and cites the original span; a correction, redaction or deletion of the rendering or of its source span rejects the vector at the barrier and purges it | CH-3 | covered | D4 0.39; source lifecycle stimulated in 1.42 (F-A39-06) |
| C-9.4-5 | Rendered text above the chunk maximum is embedded in windows, one vector each | CH-3 | covered | added for D4 0.70 (D-205) |

````

### 1.72.42 Appendix B: new rows of §10.3

Was:

````text
| C-10.3-23 | A `search` continuation call the envelope drops is counted in `next_calls_omitted`, and its token stays in the result's `continuation_token` | Q3-3 | covered | D4 0.58 (SC-I11AR8-01) |

````

Now:

````text
| C-10.3-23 | A `search` continuation call the envelope drops is counted in `next_calls_omitted`, and its token stays in the result's `continuation_token` | Q3-3 | covered | D4 0.58 (SC-I11AR8-01) |
| C-10.3-24 | A query's words, and each alternative's, match only within one span | Q4-4 | covered | added for D4 0.70 (D-205) |

````

### 1.72.43 Appendix B: new rows of §10.4

Was:

````text
| C-10.4-3 | Similarity and hub routes never support absence | X16 | covered | closed by X16 (§4.8); was: S: no similarity-only or hub-only empty answer (X16) |

````

Now:

````text
| C-10.4-3 | Similarity and hub routes never support absence | X16 | covered | closed by X16 (§4.8); was: S: no similarity-only or hub-only empty answer (X16) |
| C-10.4-4 | Spans not yet embedded do not withhold the absence statement and are named beside it; a query that could not be embedded withholds it | Q4-4 | covered | added for D4 0.70 (D-205) |

````

### 1.72.44 Appendix B: new rows of §10.5

Was:

````text
| C-10.5-17 | Control envelope fields: `status`, `sizes`, `bounds`, `next_calls[]`; `detail` stated | CM-1, CM-6 | covered | D4 0.10 |

````

Now:

````text
| C-10.5-17 | Control envelope fields: `status`, `sizes`, `bounds`, `next_calls[]`; `detail` stated | CM-1, CM-6 | covered | D4 0.10 |
| C-10.5-18 | `objection_coverage` is `null` and no text states objection coverage | S-8, X24 | structural | added for D4 0.70 (D-205) |

````

### 1.72.45 Appendix B: new rows of §10.9

Was:

````text
| C-10.9-10 | No query vector is cached | Q3-5 | structural | D4 0.52; an inspection of the process, since a cache's absence is not observable through the tools |

````

Now:

````text
| C-10.9-10 | No query vector is cached | Q3-5 | structural | D4 0.52; an inspection of the process, since a cache's absence is not observable through the tools |
| C-10.9-11 | A page whose item became unreadable omits it or is refused, and never shows it | TOKEN-1, X7 | covered | added for D4 0.70 (D-205) |

````

### 1.72.46 Appendix B: new rows of §12.1

Was:

````text
| C-12.1-25 | `record_coordination{offer_ref}` re-delivers a recorded key offer of the caller's session from its first page, writes no record, and its pages count toward the release the second call needs; it takes `offer_ref`, `task_ref`, `max_content` and `continuation_token` and no `declarations`; another session's or an unknown reference is refused alike, and any other argument is `plan_invalid{reason: argument}`, judged first | Q3-9 | covered | added for D4 0.64; revised for D4 0.65 |

````

Now:

````text
| C-12.1-25 | `record_coordination{offer_ref}` re-delivers a recorded key offer of the caller's session from its first page, writes no record, and its pages count toward the release the second call needs; it takes `offer_ref`, `task_ref`, `max_content` and `continuation_token` and no `declarations`; another session's or an unknown reference is refused alike, and any other argument is `plan_invalid{reason: argument}`, judged first | Q3-9 | covered | added for D4 0.64; revised for D4 0.65 |
| C-12.1-26 | Refusing a duplicate identifier of an unreadable key discloses the equality and nothing else | Q4-6 | covered | added for D4 0.70 (D-205) |

````

### 1.72.47 Appendix B: new rows of §12.3

Was:

````text
| C-12.3-6 | History pairs old with correction; never claims erasure | HIST-1, X31(s) | covered | residual closed by X31(s); earlier note: "never claims erasure" not asserted |

````

Now:

````text
| C-12.3-6 | History pairs old with correction; never claims erasure | HIST-1, X31(s) | covered | residual closed by X31(s); earlier note: "never claims erasure" not asserted |
| C-12.3-7 | A language-tag correction keeps the text and its revision, replaces the detected tag, and re-analyzes the span | Q4-5 | covered | added for D4 0.70 (D-205) |

````

### 1.72.48 Appendix B: new rows of §12.6

Was:

````text
| C-12.6-31 | `delete_preview{preview_ref}` re-delivers a recorded preview of the caller's session from its first page; it adds no deletion request, schedule, barrier, result record or idempotency entry, is refused `preview_changed` when the preview no longer holds, and issues the confirmation token only on its completing page; another session's, another principal's, an unknown or a non-preview reference is refused alike, and `targets` or `request_id` beside it is `plan_invalid{reason: argument}`, judged first; after a restore it is served only as its preview and session survive | Q3-9 | covered | added for D4 0.62; revised for D4 0.63 and 0.64 |

````

Now:

````text
| C-12.6-31 | `delete_preview{preview_ref}` re-delivers a recorded preview of the caller's session from its first page; it adds no deletion request, schedule, barrier, result record or idempotency entry, is refused `preview_changed` when the preview no longer holds, and issues the confirmation token only on its completing page; another session's, another principal's, an unknown or a non-preview reference is refused alike, and `targets` or `request_id` beside it is `plan_invalid{reason: argument}`, judged first; after a restore it is served only as its preview and session survive | Q3-9 | covered | added for D4 0.62; revised for D4 0.63 and 0.64 |
| C-12.6-32 | A change among dependents the caller cannot read refuses no confirmation | Q4-6 | covered | added for D4 0.70 (D-205) |

````

### 1.72.49 Appendix B: new rows of §14.2

Was:

````text
| C-14.2-16 | An entry listed as unresolved by a restore record or `restore` log entry is never decided at start-up, of any kind, until outcome evidence is recovered or it is dispositioned; D-150's intact-store rule is unchanged | BK-10 (h), RL-1 (n) | covered | added for D4 0.47 (SC-D446-01) |

````

Now:

````text
| C-14.2-16 | An entry listed as unresolved by a restore record or `restore` log entry is never decided at start-up, of any kind, until outcome evidence is recovered or it is dispositioned; D-150's intact-store rule is unchanged | BK-10 (h), RL-1 (n) | covered | added for D4 0.47 (SC-D446-01) |
| C-14.2-17 | A large operation entry is written in parts and decided and replayed as one; its barrier holds for every target or for none | Q4-1 | covered | added for D4 0.70 (D-205) |
| C-14.2-18 | Parts that no entry names have no effect at start-up or on restore; an entry with a missing or unauthentic part is unauthentic | Q4-1 | covered | added for D4 0.70 (D-205) |

````

### 1.72.50 Appendix B: new rows of §14.4

Was:

````text
| C-14.4-32 | The resolution request is a `restore_resolution` operation with its own binding, result and acknowledgement after both its `commit` and the `disposition`; start-up completes a missing `disposition`; replay recreates its row separately; other arguments are `idempotency_conflict` | BK-10 (g) | covered | added for D4 0.46 (SC-D445-01) |

````

Now:

````text
| C-14.4-32 | The resolution request is a `restore_resolution` operation with its own binding, result and acknowledgement after both its `commit` and the `disposition`; start-up completes a missing `disposition`; replay recreates its row separately; other arguments are `idempotency_conflict` | BK-10 (g) | covered | added for D4 0.46 (SC-D445-01) |
| C-14.4-33 | An entry that does not authenticate, other than a torn tail, refuses the restore | X17 | covered | added for D4 0.70 (D-205) |

````

### 1.72.51 Appendix B: new rows of §15

Was:

````text
| C-15-16 | The server key is KMS recovery state for the replica class and for a corruption restore from the base backup and write-ahead logs, and never leaves the machine without the replica | BK-11 (scan); T13 (c) for the replica class | partial | added for D4 0.49: no case restores the server key through a replica promotion or a corruption restore with the KMS state of its cut and then authenticates an earlier credential; those paths are outside the pilot's archive mode (profile 0.59 §3.5). A corruption restore made from an archive replaces the credentials and is covered by BK-11 like any archive restore |

````

Now:

````text
| C-15-16 | The server key is KMS recovery state for the replica class and for a corruption restore from the base backup and write-ahead logs, and never leaves the machine without the replica | BK-11 (scan); T13 (c) for the replica class | partial | added for D4 0.49: no case restores the server key through a replica promotion or a corruption restore with the KMS state of its cut and then authenticates an earlier credential; those paths are outside the pilot's archive mode (profile 0.59 §3.5). A corruption restore made from an archive replaces the credentials and is covered by BK-11 like any archive restore |
| C-15-17 | A purged unit's wrapped key leaves the live store; a later archive holds none and is not listed as a copy, and the deletion completes while archives continue | Q4-2 | covered | added for D4 0.70 (D-205) |

````

### 1.72.52 Appendix B: new rows of §16

Was:

````text
| C-16-22 | A smaller window still at the first cursor serves the proposals the cap cut from the first window, once | Q3-4 | covered | D4 0.54 |

````

Now:

````text
| C-16-22 | A smaller window still at the first cursor serves the proposals the cap cut from the first window, once | Q3-4 | covered | D4 0.54 |
| C-16-23 | At quota, barriers proceed and a correction's replacement text is refused | Q4-6 | covered | added for D4 0.70 (D-205) |

````

### 1.72.53 Appendix B: new rows of §18

Was:

````text
| C-18-35 | `unsupported_in_slice` | SLICE-1 | covered |  |

````

Now:

````text
| C-18-35 | `unsupported_in_slice` | SLICE-1 | covered |  |
| C-18-36 | `processing_deferred` | Q4-6 | covered | added for D4 0.70 (D-205) |

````

### 1.72.54 Appendix B counts

Was:

````text
Counts, computed from the rows below: covered 719, later-slice 3, not-testable 22, owner-blocked 3, partial 3, structural 31, total 781.

````

Now:

````text
Counts, computed from the rows below: covered 735, later-slice 3, not-testable 22, owner-blocked 3, partial 3, structural 32, total 798.

````
