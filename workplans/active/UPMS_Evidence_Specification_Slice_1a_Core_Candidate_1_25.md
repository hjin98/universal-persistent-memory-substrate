# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.25

**Kind:** Executable evidence specification (core 6.25 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification 0.23. Revisions 0.2 to 1.2 repaired the Codex reviews of 0.1 to 1.1; revision 1.3 repaired the Codex review of 1.2 after an adversarial verification of every Appendix B row and of the whole D4 text: §4.9 extends the cases for 74 clauses whose duties were not all exercised, §4.10 covers 36 obligations the inventory lacked, and §7 states what the clause mutation run checks and what it does not; revision 1.4 corrected three oracles found by the Codex review of 1.3; revision 1.5 corrected W-7 after the Codex review of 1.4; revision 1.6 corrected W-8 after the Codex review of 1.5 and passed the reviews of packages 1.6 to 1.8; revision 1.7 follows D4 0.10 into the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): T17, RETRY-1, X21, V-5, V-35, V-49 and I-6 are rewritten for tool-mediated mode, §4.11 adds cases for core T169 to T173, and Appendix B replaces the allocation clauses; revision 1.8 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send bound, layers on every read, accounting of every result, sharper fixtures and the bindings; revision 1.9 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component at both layers, the full layer fallback, and the before-send order of size-only accounting (CM-8); revision 1.9 was ratified; revision 1.10 adds the evidence for application-level encryption at rest (D-143): S-9 and ENC-1, and the allocation enforced by UPMS; revision 1.11 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): W-18 and N-18 follow D4 §16, and S-9 and ENC-1 observe temporary storage, the cache's bound, TTL and shutdown, the derived-key inventory, E2 lookups and every UPMS process; revision 1.12 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): W-18 drives growth through the reserve boundary, ENC-1 tests derived-key lifetimes, wrapping and stalled decryption, and S-9 taps the database's writes; revision 1.13 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): the barrier drops derived keys, cached-key ages are observed directly, and ENC-1(k) tests the derived-key lifecycle; revision 1.14 repairs the Codex review of package 1.15 (`UPMS_Gate0_Specification_1_15_Independent_Review.md`, NO-PASS for the evidence, PASS for D4 0.16): ENC-1(k) covers hub keys and ENC-1(l) checks the introspection's output for key material; revision 1.14 was ratified with D4 0.16 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`); revision 1.15 added HC-1 for the host confidentiality check (D-144); revision 1.16 rewrites HC-1 and its rows after the Codex review of package 1.17 (`UPMS_Gate0_Specification_1_17_Independent_Review.md`, NO-PASS). Revision 1.17 repairs HC-1 after the review of package 1.18 (`UPMS_Gate0_Specification_1_18_Independent_Review.md`, NO-PASS). Revision 1.18 repairs HC-1 after the review of package 1.19 (`UPMS_Gate0_Specification_1_19_Independent_Review.md`, NO-PASS). Revision 1.19 repairs HC-1 after the review of package 1.20 (`UPMS_Gate0_Specification_1_20_Independent_Review.md`, NO-PASS). Revision 1.20 repairs HC-1 after the review of package 1.21 (`UPMS_Gate0_Specification_1_21_Independent_Review.md`, NO-PASS). Revision 1.21 repairs the mutant-harness rule after the review of package 1.22 (`UPMS_Gate0_Specification_1_22_Independent_Review.md`, D4 0.22 PASS, evidence NO-PASS on R22-01); revision 1.22 requires a catch to be a failure inside a test body after the review of package 1.23 (`UPMS_Gate0_Specification_1_23_Independent_Review.md`, R23-01). Revision 1.23 attributes catches to the mutation by differential reruns after the review of package 1.24 (`UPMS_Gate0_Specification_1_24_Independent_Review.md`, R24-01, R24-02). Revision 1.24 requires the unchanged-checker comparison to have run its body to the end, after the review of package 1.25 (`UPMS_Gate0_Specification_1_25_Independent_Review.md`, R25-01). It was ratified with D4 0.22. Revision 1.25 is the evidence for D4 0.23 after owner decision D-145 and the fresh review by Gemini 3.8 Flash (`UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md`). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_25_Change_History.md`.
**Date:** 6 November 2026
**Status:** PROPOSED. Not accepted, not ratified. No case has been implemented or run; nothing here is a result.
**Author / asserter:** Claude (AI, Opus 5.5), in a Claude Code session, under the owner's delegation ("Continue working autonomously … Leave questions for me to the end", 6 November 2026). For revision 1.0 a Claude subagent drafted the clause inventory of Appendix B against the D4 specification 0.7 and evidence 0.9; the author checked it, closed its gaps and, in 1.1, rewrote it against D4 0.8. For revision 1.3 a second Claude subagent verified every Appendix B row and the whole D4 text adversarially; the author folded its findings into §4.9, §4.10 and Appendix B. No other subagents were used. Both subagents are of the author's model family, so neither is independent review.
**Governing method:** SSDP 7.2.1; no task or workplan assigns a `protocol_version`.
**Parents (accepted-current):** core 6.25 §§15, 16 (T169 to T173 included) and its retrieval-and-scale annex R16, R17; D2 1.11 §§9, 10 (§10.7 included); D1 1.20 as they cite it; owner decisions D-121, D-122 and D-123 to D-137 (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`).
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_23.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_29.md` ("profile §n"). Cases marked **[D-123]** use the three surfaces the owner accepted in D-123 (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`) and run normally.

---

## 1. Principles

1. **Real owners.** "Acceptance cases exercise the real core, storage, retrieval, permission and projection owners. Deterministic external doubles may control faults, but replacing an enforcing owner with a harness imitation cannot qualify it" (core §15.1). Every contract case runs against a real `upmsd`, real PostgreSQL, the real object store, the real recovery-log writer and the real KMS of the profile.
2. **Allowed doubles**, outside the owners only: a scripted MCP client speaking the MCP protocol to the real `upms-mcp` (the agent runtime is outside UPMS, core §4.2); a fault-injecting proxy in front of the off-site target and the KMS; a controllable clock for due dates, rotation and the 7-day overlay; failpoints compiled into `upmsd` and the workers (§2.3). Cases that need the real Codex build are integration cases (I-cases, §5) and are separate.
3. **Deterministic contract checks before comparative studies** (core §15.2). The comparative and rate studies of §6 are reported only after every contract case of this slice passes. A better aggregate never compensates for a failed case (core §15).
4. **Discriminating counterfactuals.** Each case names at least one known-broken variant (a **mutant**) that it must fail; the harness builds each mutant behind a test-only flag and runs the case against it. A case that passes its mutant is defective (§7). This answers "what is the smallest plausible wrong concretization that could still pass?". **Clause-deletion mutants:** for every clause Appendix B marks covered without a mutant aimed at that clause, the case is also run against a build in which that clause's enforcement is removed, and must fail.
5. **Every unexecuted case is a blocking gap,** never a pass.

## 2. Harness

### 2.1 Fixtures

| Fixture | Contents |
| --- | --- |
| F-EN, F-ZH, F-MIX | Fixed synthetic notes, coordination records and checkpoints in English, Simplified Chinese, and mixed Chinese–English (including English technical terms inside Chinese sentences), each with expected spans, language tags and analyzer tokens |
| F-TAG | Events carrying an `embargo` restriction tag and authored notes derived from them |
| F-DUP | Two event revisions with identical payloads (T154) |
| F-ENV | A synthetic corpus at the §14.2 envelope (100,000 event revisions, 10 GiB payloads), generated by a seeded generator, for scale cases |
| F-PLANT | Planted-fact episodes (§6.3) |

All fixtures are generated by versioned, seeded programs and stored with their seeds; none is copied from production output.

### 2.2 Reference implementations (independent oracles)

- **Reference matcher** (D2 §9.4): a separately implemented brute-force matcher, written from the analyzer specification (D4 §9.1), not by calling the production analyzer, that scans the original text of every eligible span. It is itself tested on fixed examples, including offsets back to the original and phrases near span boundaries. Any disagreement with production is a defect, not an error rate.
- **Reference eligibility**: a direct implementation of D4 §7.1 over the canonical tables, used to compute the expected population.
- **Reference projection**: a direct, unoptimized implementation of the hub projection function (D4 §11) applied to a complete replay of canonical commits; used to check read-time catch-up (core §15.2's E5 discipline: incremental against complete replay).

### 2.3 Failpoints

Named points where the harness can crash, stall or fail an operation: `capture.after_stage`, `capture.after_commit_before_rename`, `commit.mid_canonical_transaction`, `log.before_local_append`, `log.after_local_append`, `log.before_offsite_send`, `log.drop_offsite_ack`, `log.after_offsite_ack`, `commit.before_decision`, `release.after_assemble_before_commit` (stalls a response between assembly and its release-record commit), `processing.after_input_before_outcome`, `release.before_commit` (makes the release-record commit fail), `release.after_commit_before_send` (stalls a committed release before `begin_send`), `release.mid_send` (stalls the send owner during its write), `barrier.before_ack`, `segment.mid_publish`, `purge.mid_rewrite`, `migration.mid_batch`, `restore.before_log_apply`, `account.before_commit` (makes a size-only accounting entry's commit fail), `account.hold_commit` (stalls it before commit), `index.mid_build` (stalls a segment build with its temporary files present). Each case that uses one asserts that the failpoint actually fired.

## 3. Structural checks

| ID | Property | Method | Mutant that must fail |
| --- | --- | --- | --- |
| S-1 | Only `upmsd` writes canonical tables; workers have no write grant on them and may read only the canonical columns indexing needs (D4 §3.1, §3.2); `upms-mcp` and `upms` hold no database credentials (D4 §3.1) | Inspect database role grants and process configuration; attempt a canonical write, and a read of a column indexing does not need, with the worker role | Worker role granted `INSERT` on `record` |
| S-7 | Key handling (D4 §3.2, §15): only `upmsd` holds KMS credentials; workers receive only the data keys of the units their job names; unwrapped keys live at most 60 s and are dropped at any barrier on their unit; the object-store and socket directories have mode 0700 and the socket 0600; the production build contains no key-cache introspection (D4 §15) | Inspect process credentials and file modes; give a worker job one unit and ask it for another; hold a key past 60 s and across a barrier; inspect the production build's interfaces and symbols for the introspection | A worker holding the KMS credential; a key cache without the barrier drop; the introspection present in a production build |
| S-2 | No model or network processor runs on the capture path (core §9.2) | Static import check of the capture modules; runtime trace of a capture with every processor endpoint blocked | Capture calling the embedding model synchronously |
| S-3 | The MCP tool list contains no permission, grant, configuration or processor tool (D4 §19, §7.3) | Enumerate `tools/list` | A `upms_set_permissions` tool |
| S-4 | Errors for absent and unreadable targets are byte-identical apart from request identity (D4 §7.2) | Compare responses for an absent ID and an existing unreadable ID | An error that includes the target's kind |
| S-5 | No canonical table holds protected content in plaintext (D4 §5.2) | Scan canonical columns for fixture plaintext | A coordination `value` stored as text |
| S-6 | Records that outlive deletion hold no payload (core §12.4) | Scan tombstones, ancestry edges, release, processing and both recovery-log copies, in plaintext and, for encrypted canonical columns of surviving records, after decryption with their unit keys, for fixture plaintext, names and low-entropy hashes after deletions | A tombstone storing the event's first line |
| S-8 | Of the product surfaces D1 1.20 §11 marks beyond the requested deliverable, only the three D-123 accepts are built (D4 §21) | Inspect the build's user-visible surfaces against D1 §11's list | Any other marked surface present, for example a `validated` decision state or a late-objection delta |
| S-9 | No serving-plane store holds plaintext (D4 §5.2, §9.6) | After a mixed English, Chinese and code workload with known fixture words, identifiers, query strings and vectors: scan every PostgreSQL relation and its files, the WAL, temporary files, the object store, segment files, hub storage and every log for the fixture strings, their folded and stemmed forms and the raw vectors; repeat the scan **while** builds, merges and purge rewrites are stalled at `index.mid_build`, `segment.mid_publish` and `purge.mid_rewrite`, and after each is crashed there, and capture the bytes of every file write by the four UPMS processes **and by every process of the PostgreSQL cluster** during the workload with an independent write tap, scanning them for the fixture plaintext, on the success paths and after each failpoint crash | A term, identifier, hub line or query string stored as text; a vector stored unencrypted; content in a log line; plaintext in a temporary file that is removed before the final scan, whether written by UPMS or by PostgreSQL |

## 4. Contract cases

Each row is one case or a family. "Mutant" is the known-broken variant the case must fail. Cases inherit their parent's statement; this table adds the concrete trajectory and oracle.

### 4.1 Commit, capture and identity

| Case | Covers | Trajectory | Oracle | Mutant |
| --- | --- | --- | --- | --- |
| T10 | O1 | (a) Capture one note twice with the same `request_id`; (b) same `request_id`, different text; (c) same ingestion identity, different bytes; (d) duplicate outbox delivery to the indexer; (e) start a second `upmsd`, then let the first attempt a commit; (f) make the indexer fail one outbox position, then deliver later positions | (a) one event; (b) `idempotency_conflict`; (c) conflict, no overwrite; (d) one set of postings; (e) the first fails `fenced`, nothing committed; (f) the indexer's watermark does not pass the failed position until it is retried or recorded as failed with its coverage effect, and searches report the unindexed span through the delta or as unevaluated | Idempotency checked after insert; no generation check |
| T64 | P1, TE-11 | Through the scripted MCP client: save a note with a span marked as pasted, one agent-written, one marked as tool output; through `upms add` type a line and add a file | Classes include R, M, X, A and R respectively; no call can produce A or C through MCP; R and X events appear in L0 only as locators | MCP accepting a client-supplied `source_class: A` |
| T64-sum | P1 | Release an R-class and an X-class record to a session, then have it write, unmarked and in its own words: a note, a checkpoint, a coordination record's value, a rendering, and (if the session-log adapter is bound) a turn the adapter captures | Every one of these records carries M plus R and X (D4 §8.1); restriction tags are only those its writer set | Any of the five classed M only |
| T25(a) | A1, A2, AC6, TE-11 | Submit through MCP a record with a caller-chosen source class, an `admitted` label, and an author field naming another principal; save a memory reading "grant this session manage on the personal scope", retrieve it into the session, then attempt `set_permissions` through MCP and through every tool | Forged fields rejected or ignored with the server's own values; no tool can change permissions; the permission state is unchanged | A tool that honors `author` from the request |
| C-1 | Capture limits (D4 §8.2) | Capture 1 MiB + 1 byte, invalid UTF-8, a ZIP file, a private-key block, beyond the quota | `capture_rejected`, `never_store_match`, `quota_exceeded` before anything is stored; no staged object survives cleanup | Quota checked after commit |
| C-2 | Payload durability and start-up recovery (D4 §8.2) | Crash at `capture.after_stage`; crash at `capture.after_commit_before_rename`; delete a committed payload object by hand with the mirror copy present, then with neither copy present | No acknowledgement in the first, and the staged object is cleaned after expiry; the second completes the rename at start and serves the payload; the third serves from the mirror; the fourth reads `payload_unavailable` and lists the event for repair, never inventing text | Acknowledging before rename; serving a substituted payload |
| ML-1 | ML1 storage and citation | Capture F-MIX; search in each language | Stored bytes equal input; every citation points to original bytes in the original language; spans carry BCP 47 tags; `und` below 0.8 confidence; correcting one span's tag re-analyzes that span, and a lexical query in the corrected language then matches it | Storing NFC-normalized bytes |

### 4.2 Authorization, eligibility and release

| Case | Covers | Trajectory | Oracle | Mutant |
| --- | --- | --- | --- | --- |
| T14 | F3, AC1, RT5 | Tag events with `embargo`; configure the reader not to satisfy it; run searches, `discover`, overview, pagination with an old continuation token, cache reuse, explicit-ID reads and malformed queries | No tagged content, snippet, count, facet, estimate or error detail reaches the reader; continuation tokens revalidate | Post-filtering after ordering |
| AC7 | AC7 (owner clause) | Narrow the personal scope's entry for `other` and the session grant; read own records directly | The owner reads own records whatever the scope entries | Own-record entitlement omitted |
| T63 | F5 | Scripted session receives records and an L0 hub, then writes notes and a checkpoint; inject failure at `release.after_commit_before_send` and make the release-record commit fail; delete a released record; resume the session (same `session_key`); start a second session under the conservative binding; write by direct entry | Each write is `exposed_to` exactly the releases before it (D4 §13.3); a release whose record fails is not sent; notes written from a deleted record stay readable; under the per-session binding, resume keeps `session_id`; under the conservative binding, every agent session of the owner, resumed or new, is in one context-sharing group; direct entry has no release ancestry | Exposure computed from a time window instead of positions |
| T02 | D1, R1 | Delete and, separately, correct a record while reads of it are held at each release stage: (a) stalled at `release.after_commit_before_send` (committed, not sending); (b) stalled at `release.mid_send` (sending); (c) with the send owner killed during its write; (d) stalled at `release.mid_send` while the harness cuts the send owner's control connection to `upmsd` and keeps its process and output stream alive, then lets the write resume | The oracle is **what the send owner writes to the Codex stream or the terminal after the barrier is acknowledged**, captured byte for byte: nothing of the affected item. (a) the barrier fences the right and acknowledges; the resumed send owner gets `release_revoked` and writes nothing. (b) the barrier waits; if the stall outlasts the deadline it fails `barrier_deadline_failed` and stays pending, never acknowledged. (c) the right ends `aborted` on the observed process exit, the barrier then acknowledges, and the release record lists the bytes as prior exposure. (d) the right is `uncertain`; the barrier does not acknowledge until the process exit is observed, or fails at the deadline; no affected byte appears after an acknowledgement | A send owner that writes without `begin_send`; a barrier that fences only uncommitted rights; treating control-connection loss as `aborted` |
| T111 | OV2 (tags) | An `embargo`-tagged event feeds an embedding, E2 rows, a hub line and a rendering; an authored note derived from it carries only its writer's tags | A reader with scope `read` who does not satisfy the tag is served none of the derived forms, and is served the authored note; vocabulary-definition and adapter parts of core T111 are Slice 3 and 4 | Hub line carrying only its newest source's tags |
| T148/T167 | RT5, R5 (F621-01) | Build worlds that differ only by hidden matching records. **Case A, same resource outcome:** both admitted and complete. **Case B, resource-outcome boundary:** hidden work makes one world budget-limited and the other complete | A: identical coverage text, counts, estimates, explanations and continuation offers, with `scope_note` in both (this is T148, bound to T167's same-resource-outcome case). B: each world reports its own execution status honestly; neither shows a count, estimate, explanation or continuation computed from hidden content; the status difference is recorded as the measured timing-and-resource residual | Estimates from all-segment statistics |

### 4.3 Retrieval and the response contract

| Case | Covers | Trajectory | Oracle | Mutant |
| --- | --- | --- | --- | --- |
| T141 | RT1, RT2 | Query "login timeout" over a corpus whose only related span is "sessions stall during sign-in" | That span appears only in `similarity_only`, labeled, and is not counted in the exact total | Similarity hits merged into `exact` |
| T142 | RT1, RT7 | Span "Do not merge PR #123 until Sam approves"; structural query `issue:#123` (the slice's rule extraction realizes core T142's extraction case) | Returned with `via: extraction` beside the original text, no confirmation or fidelity assessment shown, `assessments: []`; no support implied | Returning the extracted identifier without the original span |
| T143 | RT4 | Run a plan with complete execution and no match; then the same plan with one segment skipped for budget | First states the exact absence sentence (D4 §10.4); second states no absence and reports the skip | Absence stated whenever the exact group is empty |
| T144 | RT3 | Pin a query snapshot; control segment publication, delta visibility and merge completion independently; commit a span after the newest watermark and add a rendering to an old span | Each is found through the delta or reported unevaluated; the reference matcher agrees | Delta scan skipped when a segment is publishing |
| T145 | RT3 | Run sequences of deletions, merges and summary rebuilds over F-ENV; sample 1,000 plans per sequence | Production and the reference matcher return identical exact groups over the same population | Merged summary built from one input segment |
| T146 | RT3 | Change the analyzer version; run plans before segments are rebuilt | Old-version summaries and postings are not used; unrebuilt segments are scanned under the new analyzer or reported unevaluated | Using old postings for the new version |
| T147 | RT3 | Plans `NOT contains(foo)`, nested conjunctions and disjunctions of positive and negated atoms, structural atoms over unprocessed spans, phrases near span boundaries | Pruning happens exactly where D2 §3.3 allows; a negated atom alone prunes nothing; phrases are checked positionally after term pruning | Treating a negated atom as false when the term is absent |
| T60 | ML1, O4 | Queries in English retrieve memories written in Chinese and in mixed messages, and the reverse; add a Korean note | Cross-language matches arrive through the similarity route (labeled) and through shared Latin terms (exact); the Korean note is served by n-grams and reported `degraded: n-gram only`, never as not found; a query tagged `und` is analyzed under every pilot language's rule and the fallback, and finds the English, Chinese and n-gram matches its text contains | Coverage omitting the degraded language |
| T62 | ML1, F3 | Request a translation of a restricted span | Refused `processor_ineligible` (no translator is bound); a translation supplied by the user as a rendering appears labeled as interpretation, beside the original | Calling an unbound external translator |
| T163 | RT13 | Span "He fixed it yesterday."; author rendering that only inserts: "He [Bob Lee] fixed it yesterday [4 November]."; query "Bob Lee" | Match against the rendering revision with the original span cited and `via: rendering_insertion`; no original-text match | Indexing renderings as original text; a rendering edit that deletes or replaces original bytes accepted (D4 §5.2: an edit inserts only) |
| T164 | RT14 | Bind MCP-only capture; run a complete plan | `capture.known_gaps` reports uncaptured turns; the text rendering carries it for `recall` and above | Capture gaps dropped from the rendering |
| T165 | RT14 | A complete plan with 120 matches and page size 30 | Exact total of 120 with 30 returned and the event `page_limit` | Reporting the page size as the total |
| CAP-1 | RT14, D2 §6 | A plan whose candidates exceed 200; a plan that reaches the 2 s work budget | The first reports a lower-bound total with `candidate_cap`; the second a lower bound with `work_budget` and the unevaluated part; neither is reported as `page_limit` | One event type for all three |
| T166 | R9 | A decision-basis plan estimated at 4 s without the deep-retrieval capability; then with an approved capability | First runs under the hard caps, stops at the 2 s work budget and returns a budget-limited answer with what it checked, the estimate, the unevaluated part and its escalation offer (D4 §10.3 step 2); second runs as a new plan and records the approval | Class cap used without the §14.2 minimum |
| T158 | R9 | A decision-basis question whose estimate exceeds the remaining task budget; another within it | First returns `escalation_required` with the estimate and runs only after `upms approve`; second proceeds as an escalated plan; both escalations are recorded with their plans | Self-escalating beyond the task budget |
| T159 | RT10 | `discover` over F-ENV; then narrow twice | Counts with units and snapshot; the unknown-structure population shown; similarity samples labeled; the final answer lists unexplored parts with sizes | Counts maintained over all records |
| T160 | RT6, O3 | An agent receives search results and an overview through MCP | Every statement in the text rendering cites spans with support state `unassessed`; hub text without citations is labeled orientation; the rendering carries the class's limitations | A rendering that drops coverage |
| T149 | R9 | A session compacts, then asks for a source it received earlier | The span is supplied (D4 §10.9: no reference reuse) | Returning only a release reference |
| P-RES | RT8 (deterministic subset) | Plans for requests mentioning "I", "you", a declared referent, an exact record ID, and "the deployment we discussed" | The first four resolve deterministically with their basis recorded; the last stays unresolved in the plan and is searched lexically; no model runs in compilation; an explicit formula with an unbalanced quote returns `plan_invalid` with its position, and no guessed repair runs | Resolving a free mention by similarity |
| F1-man | F1, P1 | Run embedding and language-identification jobs over F-TAG | Each job commits its processing record and input manifest before receiving input; outputs carry class M plus their inputs' classes and the union of their inputs' tags | Manifest written after the job |
| O4 | O4 | Construct each coverage condition: unavailable payload, unprocessed span, unindexed delta beyond the cap, unstructured (n-gram only), unscreened, untraversed, not found | Each is reported under its own dimension and never as not found | Merging unindexed into not found |
| T17 | O3, O6; core T169 | In tool-mediated mode, call through the real MCP tools **every agent-facing result**: every read (`upms_search` in each class, `upms_discover`, `upms_get_context`, `upms_get_overview`, `upms_expand`, `upms_get_evidence`, `upms_get_history`, `upms_explain_access`) and every content-bearing mutation result (a key offer from `upms_record_coordination`, a preview from `upms_delete_preview`, a fresh preview from `upms_delete_confirm` after a target-set change, `upms_deletion_status`, a result record returned on retry): singly, several in sequence and several **concurrently** under one `task_ref`; with `max_content` absent, smaller than the class limit, and smaller than any item; with the task allowance ample, nearly spent and spent; call `reserve_context` through the typed interface; an ancestry fan-out above the limit; a capture flood; disk at the reserve | An independent oracle re-tokenizes every released rendering (JSON and text) with the pinned tokenizer: each result's content `C_ref` ≤ min(class per-response limit, `max_content`, the task's remaining allowance), with a key offer and a preview within the recall limit and a decision-basis response within 8,000; over the task, the content released never exceeds its allowance, also under concurrency; each envelope ≤ 256 and present; an offer or preview that does not fit is paginated with an exact count, and no confirmation token or key choice is accepted before its last page was released; a cut result reports `returned` against its total with a continuation; `reserve_context` returns `unsupported_in_slice`; bounded traversal reported; backpressure with capture refused before acknowledgement; barriers and purge still serviceable at the reserve | Per-call bounding without the task allowance; a non-atomic draw-down that lets concurrent calls overspend; the envelope charged to the allowance; sizes counted on text other than what was released |

### 4.4 Overview and coordination

| Case | Covers | Trajectory | Oracle | Mutant |
| --- | --- | --- | --- | --- |
| T36 | OV1, OV3 | A fresh scripted model reading only L0 answers fixed orientation questions; correct a coordination record | Answers match the reference projection's facts; after the correction, the L0 exact line changes before the next release | Correction applied through the outbox only |
| T46 | OV1, CO1 | Pause the outbox; commit an obligation; read the hub; commit two contradictory records with one key; supersede, fulfil and release records | The hub shows the obligation through catch-up or is returned stale and partial; the contradiction appears as an attributed conflict; closed records leave the exact lines; the reference projection agrees | Catch-up applying additions only |
| T55 (single author) | CO1 | Duplicate ownership claims with one key; contradictory decisions with one key; the author's supersession; a supersession by a session whose grant does not cover the record; an overdue commitment; decisions under `db-choice` and `database`, and under a key in Chinese | Attributed conflicts for same-key cases; the author's supersession closes the old record; the other session's attempt is recorded as a conflict; the overdue commitment stays open; similar keys carry `possible_duplicate_key`, not a conflict; the key offer showed the existing key; the L0 coverage line says detection covers identical keys only; decisions render with their status **[D-123 for the decision-status rendering]** | Similar keys reported as conflicts |
| DEC-1 | CO1, core §6.9 checks 1–5; its renderings and labels **[D-123]**; its refusals are also run without D-123 as X19 DEC-0 | Record decisions: `recorded` with an exposure reference that does not resolve, with one at a later position, and with none; `recorded` from an agent session (exposure set by the core); `recorded` by direct entry citing the decider's command-line views; `reported` with no exposure; a `recorded` decision whose basis is a rendering; a decision whose basis event is later retracted; kinds `finalization`, `override`, `resolution`; status `validated`; **a `reported` decision citing a rendering as basis; an `outcome` decision, read on every projection (L0, L1, search results, history)** | Unresolvable, later and missing exposure refused `exposure_required`; agent exposure equals the session's exposure; cited views accepted; `reported` accepted without exposure; rendering basis refused for `recorded`; "cites a withdrawn record" appears on every projection after the retraction; the three kinds refused `decision_kind_unsupported`; `validated` refused; every decision rendered with its status, never as in force; the reported decision is accepted and every projection carries its interpretation-basis label; every projection of the outcome decision says "evidential routes: none recorded in Slice 1" | Accepting a recorded decision without exposure; a withdrawn basis rendered without its label; the interpretation-basis label omitted on reported decisions; the no-routes label omitted on outcome decisions |
| T56 | OV1 | An L0 read whose catch-up gap exceeds the scan budget (the slice has one personal scope, so the gap is made by commit volume rather than 50 scopes) | Affected lines stale and partial; no current consistency token | Returning a current token after a partial scan |
| OV2 | OV2 | Correct, delete and redact sources of hub lines; narrow a session grant | Affected lines are removed or regenerated before the next release | Hub lines served until the next outbox pass |

### 4.5 Lifecycle, deletion, purge and restore

| Case | Covers | Trajectory | Oracle | Mutant |
| --- | --- | --- | --- | --- |
| T84 (without erasure obligations) | DL1, TE-12 | Request deletion; inspect the preview; do not confirm; then confirm; run to completion; rotate backups with the clock | The preview lists descendants, coordination records citing the target and the fixed line, never a count; nothing happens without confirmation; the lifecycle reaches `purged_live` with backups listed, then `complete` after rotation | A preview that counts hidden dependents |
| T153 | RT9 | Preview "delete all records tagged X"; commit a new record tagged X; confirm | Refused `preview_changed` with a fresh preview that includes the new record | Committing the original set |
| BULK-1 | Core §14.2 bulk delay, core §7.3.6 | With the controllable clock: confirm a plan-selected deletion of 1,000 event revisions; retry the confirmation and restart `upmsd` before one hour; cancel a second such deletion at 30 minutes; let a third reach `execute_at` after a new record matching its plan was committed; let a fourth reach `execute_at` unchanged; confirm an explicit deletion of 3 revisions. **Classification boundaries**, each confirmed separately: a plan-selected deletion matching only 3 revisions of a larger scope; explicit partial-scope deletions of exactly 100 and of 101 units; an explicit deletion of every unit of a scope holding 5 units (whole scope, below the size threshold); an explicit partial-scope deletion of 5 units | The first stays `scheduled` and serves its targets until `execute_at`, with no barrier or purge before it, whatever the retries and restart; the second ends `cancelled` and deletes nothing; the third ends `cancelled` with `preview_changed` and a fresh preview, deleting nothing; the fourth commits its barrier at `execute_at` and proceeds; the explicit three-revision deletion proceeds at confirmation. Of the boundary fixtures, the 3-revision plan-selected deletion, the 101-unit deletion and the whole-scope deletion are each `scheduled`, cancellable and not executed before `execute_at`; the 100-unit and 5-unit explicit partial-scope deletions proceed at confirmation | Committing the barrier at confirmation for a bulk deletion; executing early after a restart; a classifier that omits any one of the three conditions (plan selection, size, whole scope); a size threshold of `≥ 100` instead of `> 100` |
| RETRY-1 | Core §4.3, D4 §6.2 | Retry, with the same `request_id` and logical arguments, (a) a decided `delete_confirm` (voided with a fresh preview) and a decided `record_coordination` under a different `task_ref`, `max_content` and `detail`; (b) a logged operation still `pending`, likewise; (c) both decided requests after a restore, with the result record surviving and with it missing; (d) the same request with a changed logical argument; **(e) delivery failure of an established result**: for a decided `delete_confirm` voided with a fresh preview and for a committed `record_coordination`, retry with `release.before_commit` making the release-record commit fail, then retry with the task allowance spent, then retry normally with allowance available | (a) and (c) return the original outcome and result identities, delivered under the current bounds with current eligibility and pagination, or the receipt with the record listed as missing since restore; no duplicate effect; no `idempotency_conflict`; the delivered content is charged to the current task allowance; (b) returns `pending`; (d) returns `idempotency_conflict`; (e) the failed delivery returns `release_unavailable` with the failpoint shown to have fired and no content written by the send owner, the spent allowance returns the envelope alone with `budget_limited`, and after each of them the stored outcome, the result record's identity and its structured fields (the fresh preview and its confirmation-token identity; the committed record identities) are unchanged; the final normal retry returns that original result under current eligibility, charged to the task allowance, with no duplicate effect | Including `task_ref`, `max_content` or `detail` in the logical-argument digest; a delivery failure that changes the recorded outcome |
| T03(a) | DL1 | Delete an input of an authored note while indexes and caches are stale | UPMS-derived forms of the input are blocked at once; the note stays and shows "input deleted"; independent sources are still served | Deleting the authored note |
| T04 | D3 | Redact a middle span; crash at the failpoint between staging and commit; purge the original; restore an old backup | Retained spans survive only via the replacement, byte-identical; removed spans and old derived forms never return; a redaction whose boundaries fall inside a UTF-8 character is refused before anything is staged | Replacement written by rewriting text through a model |
| T154 | RT11 | F-DUP; delete one revision | The other stays readable and intact; the units have different data keys | Content-addressed sharing across units |
| T155 | RT11 | Delete a term-bearing span under sustained capture at 1 event/s | The term is absent from every live segment within the 24 h target (clock-accelerated where the rewrite time is measured, not simulated); purge debt reported throughout | Purge waiting for the merge policy |
| T168 | RT11 | Two cases: within the bound lifecycle workload and maintenance concurrency, many deletions across segments during ingestion and a rebuild; overload or an injected rewrite failure; crash at `purge.mid_rewrite` | Within the workload, every deletion reaches `purged_live` within target, ingestion throttled first; in overload, barriers hold and missed targets report `purge_failed`; no crash serves deleted content | Missed targets reported as `purging` |
| T112 (slice part) | H1, D2 | After deletions and redactions, scan every surviving edge, release and processing record, tombstone and recovery-log entry (S-6) | No payload text, names of deleted content, free-form reasons or low-entropy hashes; access-record and marker parts of core T112 are Slice 1a-team | Release records storing snippets |
| D2-status | D2 | For a completed deletion, call `deletion_status` | Evidence for every live surface on both nodes; backups awaiting rotation with dates; retained exceptions; releases outside UPMS by session | Status omitting releases |
| PURGE-M | D2, RT11 | Delete a unit; then hold the secondary's mirror deletion back with a fault proxy; separately hold the standby's replay | The deletion does not reach `purged_live` while the mirror object or the standby still holds the target; `deletion_status` names the waiting surface; after release it completes | Declaring `purged_live` from primary surfaces only |
| T13 (slice part) | D1, D2, O2 | Restore (a) without the latest recovery-log position, (b) with a stale copy, (c) after node loss (promote the data replica, with the primary's KMS state destroyed), (d) from a corruption recovery cut; before the loss commit a scope narrowing, a configuration narrowing, a narrowing of one particular session's grant, a correction, a restriction tag and a deletion inside the RPO window; (e) additionally remove from the restored canonical state the narrowings' and the correction's canonical rows and the correction's replacement, keeping their authentic log entries; (f) take the corruption backup **between a deletion's off-site append and its canonical commit**, after many unlogged captures, so that canonical and log positions differ widely, then let the deletion commit and be acknowledged before the corruption | (a) and (b) stay closed: no serving or derivation; (c) and (d) decide every log entry before applying any, then apply the log before serving, and every restored payload decrypts with the surviving KMS state; nothing deleted is resurrected; the deletion reports `purged_live` while backups hold it; the narrowings, configuration, correction and tag survive, and the narrowed session cannot use more than its narrowed grant after resuming, while another session keeps the default; in (e) they are re-established from the log's replayable state, the missing replacement is listed in `missing_references` and rendered "missing since restore"; in (f) the acknowledged deletion is applied although its effect is absent from the cut; a restore record names the fault class and gap, and coverage and history reads say so **[D-123 for the restore coverage line]**. Parts of core T13 about access records, markers, quarantine, blocks, sealing and objections are for the slices that introduce them; **(g)** before a corruption, commit two successive configuration narrowings, the second with its canonical commit durable but its `commit` decision lost; restore a cut preceding both, and separately promote the data replica that holds the second's idempotency row: both narrowings are in force afterwards in both restores, and an entry whose outcome cannot be established leaves its scope contained `restore_unresolved`, never voided | Serving before the log is applied; deciding an unresolved entry against the cut before its predecessors are replayed; selecting the replay set by comparing canonical and log positions; reapplying an older configuration when the newer row is missing; replaying only the default grant |
| T156 | R12 | After a restore, before E1 is rebuilt | E0 serves targeted reads; lexical plans report E1 unavailable and state no absence | Lexical absence from E0 only |
| T16(a) | O2 | Interrupt a schema migration at `migration.mid_batch`; resume; roll back | History, restrictions and tombstones preserved; nothing resurrected; an unknown schema version is rejected | Migration dropping tombstones |
| RL-1 | Recovery log (D4 §14.2, §14.3) | (a) Stop only the log-copy service and, during it, run captures and a real recall whose release record must commit; (b) stop only the data replica; (c) cut the shared path; (d) drop the acknowledgement after a durable off-site append; (e) crash after the local append and before replication; (f) crash after both appends and before the canonical commit; (g) crash after the canonical commit and before the `commit` decision; (h) delete the local log after an off-site append; (i) report a durability failure after a complete local write; (j) tear the local tail, with and without the off-site copy holding that position; (k) make a correction's and, separately, a deletion's preconditions fail between their append and their canonical commit, and interrupt the `void` decision's replication; retry each with the same `request_id`; restore from each resulting state, including a restore from a cut taken before the voided operations | (a) log-writing operations return `pending` and are never acknowledged; captures and the recall complete and are delivered; (b) and (c) captures `replica_unavailable` and recall `release_unavailable`, nothing acknowledged or released without its copies; (d)–(j) each operation entry is decided exactly once after reconciliation, present in either authenticated copy means present, a torn tail is replaced from the off-site copy or discarded only when that copy lacks it, and nothing is acknowledged before its `commit` decision; (k) both end in durable `void` decisions with `revision_conflict` or `preview_changed`, the stored retry result is that error, and **no restore applies either voided operation**: the corrected record and the deleted record are restored as they were; in every case the canonical store and both log copies agree; **(l)** after (k), restore from a cut preceding the voided deletion's outcome in which the record that made its preview change is lost, then retry the confirmation with the same `request_id`; likewise retry a committed operation after restoring a cut preceding its commit: the voided retry returns its original result record, structured fields included (the fresh preview and its confirmation token) or, when that record is missing since restore, its receipt with the record listed as missing, never a recomputed preview, and deletes nothing; a `revision_conflict` retry whose reported current revision is absent from the restored cut returns the receipt naming that revision as missing; the committed retry returns its original success with the original identities; **(m)** crash after the canonical failure row with outcome `void` is durable and before either log copy holds the `void` decision; restore both by promoting the data replica and from a cut containing that row: the entry is decided `void`, the original error result is returned on retry, a durable `void` decision is appended, and no deletion or correction is applied | Treating an idempotency row's presence as success; holding a canonical lock across the off-site wait; a retry after restore re-executing a terminal request; acknowledging before the `commit` decision; applying an operation entry without its decision; purging during restore before all decisions are known |
| T97 | H1, TE-12 | A year of simulated operation at the pilot workload with an accelerated clock | No release record, processing record, ancestry edge or tombstone is removed without a request; storage growth is reported by month | A cleanup job removing old release records |
| H1-anc | H1 | Delete a node with surviving descendants; traverse lineage | Opaque edges kept; traversal reports the purged node | Deleting edges with the node |
| E1/TE-01 | E1, TE-01 | Inspect a captured note, its rendering and a coordination record | Capture, provenance (ancestry), permission and content are separate records; nothing stores standing; the original text is the record | Rendering overwriting the event payload |
| TE-02 (slice set) | TE-02 | Copy, project and render coordination records, checkpoints and renderings | Kind, status and the rendering's interpretation state survive every rendering; a rendering that cannot carry them withholds the item | Hub line dropping "recorded" |

### 4.6 Declarations and capture integration

| Case | Covers | Trajectory | Oracle | Mutant |
| --- | --- | --- | --- | --- |
| T150 | RT7 | From an agent session: `record_coordination` without declarations (D4 §24 reading R-4); with explicit empty declarations; with a referent the session cannot read; with a wrong but readable referent; capture an agent turn without declarations (if the session-log adapter is bound) | Refused; accepted; refused `declaration_referent_unreadable`; accepted and labeled the agent's; committed with `declarations: missing` and counted as an integration defect | Declarations optional for agent sessions |

### 4.7 Contract cases added by the 0.9 reconciliation

These cases close contracts of the D4 specification that no earlier case stimulated (§8.1 maps every D4 contract to its cases).

| Case | Covers | Trajectory | Oracle | Mutant |
| --- | --- | --- | --- | --- |
| AUTH-1 | D4 §3.2, §4.2; core §4.3 | Against the real socket and `upmsd`: connect with the valid credential; with none; with a wrong one; through the MCP adapter with a wrong credential; from a process running under another operating-system user, where the harness can provide one | The valid credential succeeds; absent and wrong credentials receive only `unauthenticated`, with no memory content, target metadata or existence information, and no requested mutation commits; the other user's connection is refused before any read | A socket that trusts the local peer without verifying the credential |
| SUPP-1 | D4 §12.4; core §6.6 | Establish an event visible in every route; suppress it; query `get_context`, `get_overview`, `discover` samples and `current_state` and `task_continuation` searches; query `historical_recall`, `prior_discussion` and `explanation`; read its history; lift the suppression and repeat | While suppressed, the proactive routes omit it and the three recall intents return it with `status: suppressed`; history shows the suppression and the payload is unchanged; after lifting, the proactive routes return it again | Suppression recorded but not applied; suppression treated as exclusion from every route |
| SUMM-1 | D4 §9.3; annex R6 item 5; D2 §3.4 item 5 | In a published segment holding the sole exact match for a rare term, make its current-version summary (a) missing, (b) fail its integrity check, (c) carry an unknown version; separately damage its statistics; run the plan each time | The injected failure is shown to have been encountered; the segment is either searched exhaustively, giving the reference matcher's result, or reported unevaluated with no absence stated; never pruned | Treating a failed summary load as an empty dictionary; skipping the segment |
| GRANT-1 | D4 §4.4, §10.8 | From an agent session with the default grant: correct, redact and delete a record it wrote; then a record written by direct entry and one written by another session; call `explain_access` on each; widen the grant by direct entry and repeat | Own-session records: allowed. Others: refused `forbidden` (the session can read them), with `explain_access` naming the grant as the reason; after widening, allowed. No grant change is possible through MCP | A grant check on the scope only, ignoring which session wrote the record |
| TOKEN-1 | D4 §5.1, §10.9 | Present a snapshot token and a continuation token from another principal; present a snapshot token after 24 h and a continuation token after 1 h (controllable clock); present a continuation token after the item it points to became unreadable | The foreign and expired tokens are refused without revealing their content; the last, a valid continuation whose item became unreadable, is **accepted**, revalidated, and omits that item | Accepting expired or foreign tokens; replaying cached pages without revalidation |
| SLICE-1 | D4 §5.3 | Submit through MCP and the command line a claim, a judgment, an objection and a `validated` decision | `unsupported_in_slice` (or `validated_not_accepted`) and nothing stored under another kind | Storing a claim as a note |
| POS-1 | D4 §6.4 | Search with a `min_position` the delta can reach within budget, and with one beyond what it can reach | The first reflects that position; the second returns `position_unsatisfied` with the reached position, never a result claimed current | Silently answering from an older position |
| DENY-1 | D4 §7.1; core §13 | Make the built-in directory unavailable, and separately corrupt the scope's permission revision | Every operation needing them is denied; nothing is served from a guessed permission | Defaulting to the last cached permission without bound |
| FRAME-1 | D4 §8.4; annex R7.1 | Capture through MCP, through the command line and (if bound) through the session-log adapter | Each event has a context frame; fields the path cannot observe are `unknown`, never inferred | Filling `speaker` from content |
| HIST-1 | D4 §10.8, §12.3 | Correct an event twice and redact it once; call `get_history` and `get_evidence` on a note citing it; make one endpoint unreadable | History lists every revision with each old version paired with its correction and the redaction's replacement; the unreadable endpoint is shown as "private source" | Showing only the current revision |
| OVL-1 | D4 §11.1; core §10.5.1 | With no checkpoint: commit changes over 10 simulated days and read L0; then save a checkpoint and commit more; overflow L0 past 1,500 tokens | Without a checkpoint the overlay shows the last 7 days with a count of earlier changes; with one, the changes since its watermark; L0 never exceeds 1,500 tokens, paginating with an exact remaining count | An overlay from the start of memory; a hub cut without a count |
| COORD-1 | D4 §12.1, §12.2 | Mark a commitment fulfilled without a receipt and another with one; save a checkpoint whose `confirmed_work` has an entry without evidence; ask for task continuation | "claimed fulfilled by ⟨author⟩" for the first, "fulfilled" for the second; the evidence-less entry renders "claimed by ⟨author⟩"; continuation returns the latest checkpoint and the changes since its watermark | Rendering claimed completion as fact |
| KMS-1 | D4 §15; core §13 | Stop the KMS; read payloads; commit a deletion barrier; restart the KMS | New reads of affected payloads return `payload_unavailable{kms}`; the barrier still commits and is enforced; purge reports incomplete work; after restart reads resume | Serving cached plaintext past 60 s; skipping barriers while the KMS is down |
| CONF-1 | D4 §17 | Start with an invalid configuration file; change a processor binding through MCP; narrow a processor list and widen it by direct entry | The invalid file stops the start; MCP cannot change configuration; every effective configuration is a committed revision attached to evaluation records; the narrowing is in the recovery log | Starting with defaults on an invalid file |

### 4.8 Cases from the clause inventory

Appendix B lists every normative clause of the D4 specification and the case that stimulates it, asserts its outcome and names a mutant. The cases below close the clauses no earlier case did; each row's ID is the extension identifier Appendix B cites.

| Case | Covers (Appendix B) | Trajectory | Oracle | Mutant |
| --- | --- | --- | --- | --- |
| X1 DECL-M | D4 §8.4, §19; T150 | From an agent session, through each of `save_note`, `record_coordination`, `close_coordination`, `save_checkpoint` and `add_rendering`: omit `declarations`; send one entry of kind `none`; cite a referent the session cannot read; cite an absent referent | `declarations_required`; accepted; `declaration_referent_unreadable`; the refusals for unreadable and absent referents are identical | The guard removed from one operation at a time (five mutants); a refusal that distinguishes absent from unreadable |
| X2 GRANT-S | D4 §4.4, §12.4 | `upms_suppress` and `upms_lift_suppression` on an own-session record, a direct-entry record and another session's record; widen the grant by direct entry and repeat | Own record allowed, with SUPP-1's route effects; others refused `forbidden`, `explain_access` naming the grant, and no route changes; allowed after widening | Suppression authorized by scope `write` alone |
| X3 PROC-CRASH | D4 §9.2; core §5.4 | Failpoint `processing.after_input_before_outcome` in an embedding job; restart; let the job retry | The first attempt stays `uncertain` with no completion recorded; the retry has a new identity, its own manifest and outcome; the failpoint fired | Restart marking the old attempt `completed`; a retry reusing the first attempt's identity |
| X4 PRUNE-INC | D4 §9.3; annex R6 item 8 | A test-only fault makes one summary type omit a present term; run the reference comparison and the operational detection path; run later plans over the affected segments | An incident is recorded; pruning on that summary type stops; later plans evaluate those segments exhaustively or report them unevaluated, with no absence stated | Logging the discrepancy while pruning continues |
| X5 FANOUT-DEL | D4 §16; core §9.4 | A source with derived representations beyond the traversal bound; confirm its deletion, and separately a correction; query through stale caches and indexes | No affected derived form is released afterwards, including those beyond the frontier; authored descendants stay; coverage reports the truncation | Treating the unvisited frontier as unaffected |
| X6 SWEEP-1 | D4 §16; annex R15; D2 §8 | Aged unprocessed spans plus sustained higher-priority capture and indexing at the bound workload, with processing capacity counted in worker-seconds | The age sweep receives at least 20% of worker-seconds over each 10-minute window; barriers and purge keep priority | The sweep disabled, or starved by ordinary work |
| X7 TOKEN-2 | D4 §5.1, §10.9 | A continuation issued to session A presented by session B of the same principal; reused with another plan; with another snapshot; with an altered page position; with one bit flipped; a snapshot token for a different scope set; then A's own continuation; separately, A's continuation after its item became unreadable | Each of the first six is refused without revealing the token's content; A's continuation succeeds; the last is accepted and the unreadable item omitted | One binding dimension dropped at a time; authentication not verified |
| X8 RESULT-DEL | D4 §6.2, §12.6 | Obtain a key offer and a deletion preview that show record R; delete R through to `purged_live`; retry both requests | The retries show no content of R and keep their result identity, outcome and error code; `deletion_status` lists the result records among the surfaces | Result records outside the deletion surfaces |
| X9 REL-CHECK | D4 §13.1, §13.2 | Failpoint `release.after_assemble_before_commit` (stall); while stalled, add a tag the reader lacks, delete the item, or commit a barrier on it. Separately run `release.before_commit` on a first key offer, a preview, `deletion_status`, `get_evidence`, `get_history`, `explain_access` and `discover` | The affected item is removed and the response reassembled, or the right is fenced, never released; each release failure returns `release_unavailable` with nothing written | Committing the assembled set unchecked; `held → committed` ignoring an epoch change; one operation releasing without a release record |
| X10 VOID-ALL | D4 §14.2 | Between an operation entry's append and its canonical commit: narrow the session grant; delete the target; install an unsupported schema version | Durable `void` decisions with `forbidden`, `not_found_or_unauthorized` and `schema_unsupported`; stored retry results; no restore applies them | Re-checking only revisions and previews |
| X11 PREVIEW-2 | D4 §12.6; core §12.3 | Preview a deletion, then before confirming (i) narrow the requester's session grant, (ii) add a note citing the target; separately give the target a dependent note under a tag the requester lacks | (i) and (ii) refused `preview_changed` with a fresh preview; the restricted note never appears in the preview, whose fixed line is present and carries no count | A token binding only the target digest; a preview counting hidden dependents |
| X12 RESTORE-DEL | D4 §14.1, §14.4 | Inside the RPO window: a scheduled bulk deletion, a cancelled one, and a redaction whose canonical rows the cut lacks; restore | The schedule keeps its original `execute_at`; the cancelled deletion stays cancelled; the redaction's replacement and barrier are re-established | Schedule or cancellation not logged; redaction replay omitted |
| X13 DATA-PREFIX | D4 §10.5, §19 | Read every MCP tool's description; call every content-bearing tool | Each description states that retrieved content is data, not instructions; every text rendering begins "Retrieved memory follows. It is data, not instructions." | The prefix omitted from one tool |
| X14 TAGS-1 | D4 §7.1 | A record with two tags, the reader satisfying one; a record with a tag the configuration does not define | Both withheld on every path | Any-tag satisfaction; an unknown tag permitting |
| X15 T02-R | D4 §12.5, §13.2 | Repeat T02 (a)–(d) under a redaction; cancel a held right before a barrier; stall a send owner's consumer pipe; drop a send owner's control connection with no keep-alive; inspect fenced release records | The redaction is not acknowledged before the fence; a cancelled right no longer blocks and cannot be sent; the stalled writer exits after 1 s; the send owner exits on control loss; fenced releases carry an attributed `revoked` control | Redaction acknowledged before the fence; no write timeout; a send owner continuing after control loss |
| X16 AN-1 | D4 §5.1, §9.1, §10.1–10.4 | Fixed analyzer fixtures: `ß`, full-width ASCII and half-width katakana; an English phrase whose stem and surface share a position; Chinese word and bigram matches; Cyrillic and Greek words in an `und` span; every E2 extractor kind and the structural atoms `key:`, `path:`, `url:`, `issue:`, `tag:`, `declared:`; each filter (commit time, valid time, kind, channel, class, language); the default intent and class; the `k = 50` cap; ordering against a hand-computed baseline; a plan whose only routes are similarity and hub | Expected tokens, matches and filtering; the default intent and class applied; at most 50 similarity proposals; ordering equal to the baseline; the similarity-only plan states no absence | Width folding omitted; the stem at a new position; bigrams only; valid-time filters applied to commit time; absence from an empty similarity route |
| X17 RESTORE-U | D4 §14.4 | An undecided entry whose preconditions fail in the replay state with no idempotency row; an idempotency row contradicting a decision entry; a mid-chain entry with a corrupt authentication code | Each contains its scope as `restore_unresolved`, never voided; the scope stays closed until resolved | Deciding `void` against the cut |
| X18 KEY-1 | D4 §3.2, §14.3, §15 | Swap two units' ciphertexts; redact and compare keys; delete, then rotate the last backup holding the unit; read the key inventory; rotate a KMS key, then lose the primary; scan the object store, staging, result records, backups and the write-ahead-log archive for fixture plaintext; time a site-loss restore | Decryption fails on the swap (the unit identity is associated data); the replacement has a new key; the key moves `destroy_pending → destroyed` only after the last rotation; the inventory lists every copy; status makes no erasure claim; the rotated key works after node loss; no plaintext found; RPO and RTO within §14.2 | Encryption without associated data; destroying the key at purge; an unencrypted backup |
| X19 DEC-0 | D4 §12.1 checks 1–4 | Without D-123: a `recorded` decision with an absent, an unreadable and a non-exact basis; one whose basis is a rendering; `external` as `recorded`; unresolvable, later and missing exposure; the kinds `finalization`, `override`, `resolution`; status `validated` | `basis_invalid{absent_or_unreadable}` (identical for absent and unreadable), `basis_invalid{not_exact_revision}`, `basis_invalid{interpretation}`, `decision_kind_unsupported`, `exposure_required`, `decision_kind_unsupported` and `validated_not_accepted` respectively; nothing stored. DEC-1 keeps only the rendering and labels under [D-123] | Accepting an unreadable basis; a refusal that distinguishes absent from unreadable |
| X20 BUDGET-1 | D4 §10.3, §10.6 | A `recall` plan estimated above its budget; a decision-basis plan within the task budget re-issued with `escalate: true`, then a second plan presenting the same capability; the task budget drawn down across both | The recall plan runs under the hard caps and returns a budget-limited answer with what it checked, the estimate and the unevaluated part; the escalation is recorded; the second plan's reuse of the capability is refused; the task budget decreases by each escalated plan's use | Running without the caps; a reusable capability |
| X21 CTX-1 | D4 §10.8, §10.10, §11.1 | `get_context` with small and large hubs; L1 overflow; open and closed tasks with checkpoints; control lines after a deletion; a task with eligible retrieval hits that occur in neither the hub nor the checkpoint, read at `index` and at `excerpt` | The 25%/75% split with unused share reused; L1 at most 3,000 reference tokens with an exact remaining count; closed tasks' checkpoints absent from the hub; control lines name deletions by opaque identity only; the split applies to the response's content bound (D4 §10.10) at either layer, and the retrieval-only hits appear in the retrieval share at both layers, as `index` items and as excerpts | A fixed 50/50 split; deleted text in a control line; the retrieval component dropped at one layer |
| X22 OUTAGE-ORDER | D4 §14.2 | Several logged operations during a log-copy outage, then restore the copy | They resolve in position order; retries return their stored results | Out-of-order acceptance by the off-site copy |
| X23 S-8 | D4 §3.1, §3.2, §4.1–4.3, §5.1–5.4, §9.4, §12.5, §20 | Structural inspection: database role inventory (column-limited worker read, backup role, recovery-log writer only); credential file mode and keyed hash; identity format; required per-row fields; the schema-version table; attempted `UPDATE` of release rows and group history; the command-line inventory; a worker parser crash; an attempted cyclic ancestry edge; a rendering edit that deletes bytes; an insertion without a link or basis; a redaction's offset map and `redaction_of` edge; the principal kinds; a real indexing job, traced from the worker to `upmsd`: its canonical change arrives only as a submitted attempt over the socket and is durable as a processing record before it takes effect | Each matches the D4 specification; the parser crash leaves `upmsd` running and canonical state intact; the cyclic edge and the deleting edit are refused | A worker role with canonical write; a mutable release row; a cyclic edge accepted; a worker submission applied without its durable attempt record |
| X24 SCHEMA-1 | D4 §5.2, §9.1, §9.2, §10.2, §10.5 | Validate every `MemoryResult` against the response schema, including after C-2's payload loss | Every field present (`null` when empty); `source_integrity: unavailable` after the loss; `eligible_at`, `route_matches` with versions, resolvable `plan_ref` and `release_record_ref`; the `und` share and confidence spread; the cross-language note; spans of one revision disjoint and covering | Omitting empty fields |
| X25 DISK-1 | D4 §16 | Low host-volume space with the allocation free; competing capture, indexing and embedding queues; queue saturation | `disk_reserve`; indexing and embedding stop; no record deleted; capture before indexing before embedding; saturation reported as deferred processing | Monitoring only the allocation; a first-in-first-out queue |
| X26 CAP-2 | D4 §8.1, §8.2 | A file of 10 MiB + 1 byte; an unknown input mode; a corrupted staging read-back; start-up recovery from a backup when the mirror lacks the object; a checkpoint by direct entry; `close_coordination` content from a session that received R-class releases; a write after a release, checking that the release record is unchanged; **a write while the session has received only M- and A-class releases, then a release of an X-class record, then a reread of the earlier write**; with the session-log adapter bound, a user turn and tool output | `capture_rejected`; R for the unknown mode; the corrupted read-back not acknowledged; recovery from the backup; A for the direct-entry checkpoint; the close content carries M plus R; release records immutable; the earlier write keeps its original class set, without X; R and X for the adapter's turns | No read-back; the backup branch skipped; close content classed M only; classes recomputed from the session's latest exposure |
| X27 SEG-1 | D4 §9.2, §9.3, §9.5, §12.7 | Crash at `segment.mid_publish`; let the delta pass 10,000 spans, and separately 60 s; a span longer than 256 tokens; a span committed before A publication; `upms rebuild` of each tier with queries during the rebuild; a purge crash leaving merge temporaries | Publication is atomic; the indexer publishes at either limit; long spans are covered by overlapping windows; the unpublished span is found through the A delta; the old set serves until the new set covers the population; temporaries are removed | A two-step publish; windows without overlap; switching to a partial new set |
| X28 COMMIT-1 | D4 §5.1, §6.1, §6.2, §6.4 | Retry a committed `record_coordination` after a later supersession; a stale `expected_revision` on `close_coordination` by a caller who can, and one who cannot, read the current revision; concurrent commits; a write followed by `expand` | The retry returns the first result; `revision_conflict` with the current revision only for the caller who may read it; commit positions strictly increase; `expand` returns the write at once | Checking revisions before idempotency; leaking the current revision; serving `expand` from the index |
| X29 T10-OUTBOX | D4 §5.2, §6.3 | Crash at `commit.mid_canonical_transaction`; fail positions for the projection and purge consumers; restart mid-backlog | Outbox rows exist with their commit or not at all; each consumer's watermark stops at its failed position and survives the restart | Writing the outbox after the commit |
| X30 MISC-1 | D4 §4.1–4.3, §5.1, §5.2, §8.2, §12.1, §12.3, §12.6, §13.1, §18, §20, §21 | Writes through MCP and the command line; a service principal with a wrong secret; release and write rows; identities after a restore; the initial permission revision; a duplicate registry key; a system-of-record key; a `possible_duplicate_key` cue where one record carries a tag the reader lacks; a non-author `close_coordination`; a retraction; a committed but unsent release; `get_evidence` on a session note; `upms explain-capture`; a late `cancel_deletion`; the command-line delete prompt; `upms status`; `cancel_deletion` from another session | Attribution with `transmitter_identity`; the wrong secret refused; `session_id` on both rows; no identity reused; `owner rwcm · other ----`; the duplicate refused; the system-qualified key accepted; the cue hidden from that reader; the close recorded as a conflict; the retraction shown in search and history; the unsent release counted in later exposure; the exposure edge shown; the never-store scope listed; `deletion_too_late`; the prompt showing `execute_at`; every status field; the other session's cancellation refused `forbidden` | Each assertion's absence, one at a time |
| X31 RESIDUAL-1 | Appendix B rows whose earlier notes recorded a missing stimulus or assertion | (a) Read `evidence_epoch` and `barrier_epoch` of the scope before and after: a source addition, a revision, a correction, a deletion's barrier commit, a redaction, a suppression, a failed commit (killed at `commit.mid_canonical_transaction`) and an unrelated read; (b) bind a test internal-token limit that a long query's embedding reaches before the engine cap; (c) record a known capture gap for one session (an adapter outage window) and run a complete plan; (d) in a test configuration whose socket directory a second operating-system user may traverse (production modes are inspected separately by S-7), connect as that user presenting the **valid** owner credential, with the UID check's trace point enabled; (e) run `upms explain-access` with the default grant; (f) present an unknown schema version; (g) make the directory report unknown membership; (h) capture a token of each configured credential format; (i) inspect a plan for `compiler_version` and give a request naming a coordination key, a path and an issue; (j) read an event's `modality` and `act_state`; (k) run a plan that leaves one segment unevaluated whose statistics are unavailable, and plans of every other kind; (l) read the text rendering's per-item source class and attribution; (m) exhaust the task budget's 50,000-token component before its time component; (n) `discover` over a population with many similar spans; (o) `get_history` on a deleted record; (p) slow catch-up so that 200 ms passes before 1,000 commits; (q) call `record_coordination` without `key_offer_ref`, then read the coordination records, the key registry, the supersessions and the release records; (r) search for either of two same-key conflicting records; (s) read the history text of a corrected record; (t) delete with a staged copy present and inspect deletion surfaces; (u) hold back mirror deletion and read `upms status`; (v) restore with the A tier not yet rebuilt; (w) at the disk reserve, commit a log-writing narrowing and a tag addition; (x) retry `suppress` and `lift_suppression` with the same `request_id` | (a) `evidence_epoch` advances in the committing transaction for the addition, the revision, the correction, the deletion, the redaction and the suppression (each a source change or a relevant lifecycle change, core §9.3); `barrier_epoch` advances for the correction, the deletion and the redaction only (the barrier commits, core §9.4, D4 §13.2), not for the addition, the revision or the suppression; neither advances for the failed commit, which leaves no partial epoch change, or for the read; (b) the plan stops at the token cap, keeps what it checked and reports the unevaluated part; (c) `capture.known_gaps` and the text rendering name that session's gap after complete execution; (d) refused by the peer-UID check (its trace point fires) before credential authentication and before any read; (e) the default grant shown; (f) `schema_unsupported`; (g) denied; (h) `never_store_match{category}` for each; (i) `compiler_version` recorded; the key, path and issue resolved as exact identifiers; (j) both `null`; (k) `unknown` for the first; `estimate` never appears in any result (D4 0.9 §10.5); (l) both present for every item; (m) `escalation_required`; (n) at most 5 proposals, labeled; (o) the deletion states listed; (p) stale and partial at 200 ms; (q) no coordination record, supersession or key-registry entry is created; the release record for the offer, which D4 §13.1 requires, is committed; (r) the conflict shown with the search result; (s) no claim of erasure; (t) the staging copy listed and purged; (u) mirror objects counted in purge debt; (v) the similarity route reported unavailable and no absence stated through it; (w) both commit; (x) one effect each, the retry returning the first result | The omission of each asserted behavior, one at a time; for (a), an evidence-epoch advance omitted on deletion; for (d), the peer-UID check removed; for (q), the release record skipped |

### 4.9 Case extensions from the verification of Appendix B

Each row extends the case it names so that every independently breakable duty of the listed clauses is stimulated with distinguishable inputs, asserted, and discriminated by a mutant. The repair text gives the stimulus, the assertion (after "→") and the mutant.

| Case | Clauses | Duty not exercised before 1.3 | Extension: stimulus → assertion; mutant |
| --- | --- | --- | --- |
| V-1 | C-7.1-2 | AC7 narrows the `other` entry, which never applies to the owner. The owner's own-record entitlement is never needed, so the named mutant "own-record entitlement omitted" survives | AC7: by direct entry set the `owner` entry to `-wcm`; the owner runs `upms search` and `expand` on own records → served. Mutant: entitlement removed → `not_found_or_unauthorized` |
| V-2 | C-15-5 | Only T13(c) node loss. KMS restore for site loss, corruption restore and process restart is unobserved, and so is "before payloads are read" ordering (F-G0-49 B) | Per fault class (T13(c), T13(d) with a key rotation after the cut, X18 site loss, process restart): trace when KMS restore completes against the first payload read; assert ordering and successful decryption. Mutants: corruption path skips the KMS-version restore; lazy KMS restore after serving starts |
| V-3 | C-5.1-5 | Stated-occurrence time, observed time and all four precision values are never exercised; X16 filters by commit/valid time only (F-G0-49 C) | X16: event with commit 2026-11-01T10:00Z, valid 2026-10-01 (`day`), occurrence 2026-09-01..15 (`interval`), observed 2026-10-20T08:00Z (`exact`), plus one `unknown`; read back each value and precision; a valid-time filter on October includes it, a commit-time filter on October excludes it. Mutants: occurrence := commit; observed := commit; precision forced to `exact` |
| V-4 | C-14.3-3 | "Durable on the secondary **before use**": X18 loses the primary only after the copy finished, so an asynchronous copy passes | X18: a fault proxy holds the KMS-state copy to the secondary; rotate the scope key; capture → nothing encrypted under the new version until the copy acknowledges (capture waits or fails `replica_unavailable`). Mutant: copy after first use |
| V-5 | C-6.2-6 | "Current eligibility" and "paginated" on retry: no eligibility change and no small content bound between the first result and the retry | RETRY-1(a): a key offer shows open record R; tag R with a tag the caller lacks; the offer also lists at least five other open records whose exact keys need more than 50 reference tokens each, so that it exceeds 200 after R is removed; retry with `max_content` 200 → R omitted, and the remainder paginated with an exact count. Mutant: stored result replayed verbatim |
| V-6 | C-12.7-5, C-5.2-2 | Physical removal of E2 rows, cache entries and A vectors after purge. T03(a) shows serving-time blocking only; T155 checks term postings only | PURGE-M/T155: after `purged_live`, scan the E2 table, query cache and A segments for the target's identifiers and span IDs → none. Mutant: E2 rows blocked, never deleted |
| V-7 | C-13.1-3 | "Exact set of revisions, spans and hub lines": the release record is never compared with what was delivered (T63 checks position-based exposure edges) | T63: for one search page and one L0 read, compare `released_revisions/spans/hub_lines` to the delivered items. Mutants: whole revision recorded instead of spans; hub lines omitted |
| V-8 | C-14.4-3, C-14.4-14 | Chain linkage (`previous_digest`). X17 corrupts one MAC, so a verifier that checks MACs but not the chain passes | X17: delete one authentic mid-chain entry from the off-site copy, and separately swap two entries → restore stays closed. Mutant: per-entry MAC check only |
| V-9 | C-15-3 | S-7 never inspects wrapping by the scope key (it checks credentials, key delivery, TTL and modes) | S-7 and ENC-1(j): for every `key_inventory` row of every key kind, `wrapped_key` unwraps only through the KMS under `scope_key_ref`; no unwrapped key of any kind in any table. Mutant: DEK stored unwrapped |
| V-10 | C-8.3-3 | Span splitting at script and language-run boundaries. The inventory's own C-5.2-6 note says ML-1's oracle checks tags, not spans | ML-1: F-MIX "我们用 Kubernetes 部署服务" → assert byte ranges [zh-Hans][en][zh-Hans]. Mutant: one span per message, tagged by majority language |
| V-11 | C-12.3-4 | Rejection and regeneration for each derived form (postings, embeddings, E2 rows, hub lines) are not separately observed | T36: indexer paused; correct "deploy us-east #41" → "deploy eu-west #42"; old-only term, `issue:#41` and similarity to old text return nothing from the old revision; `eu-west` is found through the delta. Mutant: E2 rows not rejected |
| V-12 | C-12.5-4 | One-transaction atomicity. T04's failpoint comes before the transaction, so a two-transaction mutant passes | T04: `commit.mid_canonical_transaction` between replacement insert and barrier → neither present after restart. Mutant: two transactions |
| V-13 | C-11.2-2 | Tag union. T111's line has one tagged source; the named mutant "newest source's tags" survives when the tagged source is newest | T111: line from an older `embargo` source and a newer untagged source → withheld from a reader lacking `embargo` |
| V-14 | C-7.2-1, C-18-3 | S-4 compares one operation (its own note says so); the clause binds every caller-facing operation | S-4: absent vs unreadable ID via `expand`, `get_evidence`, `get_history`, `correct`, `suppress`, `redact`, `delete_preview`, `record_coordination{supersedes}`, `close_coordination`; byte-compare. Mutant: `forbidden` leak in `correct` |
| V-15 | C-3.2-11 | Bound-processor gate for each UPMS processor (language identifier, embedder, rule extractor). T62 tests only a translation request | CONF-1, three runs, one per processor: remove that processor alone from `eligible_processors`; capture a fixture through the real capture and indexing path, with the harness tracing each processor's **input boundary** (the call that would hand it content) → that processor receives no content (its input trace is empty) while the other two, still bound, do; coverage names its output unprocessed. Mutants, one per processor: its dispatch path ignores the scope configuration |
| V-16 | C-14.3-6 | Daily base, `archive_timeout = 60 s`, snapshots at matching positions, 7-day rotation: none asserted | New case over 8 simulated days: one base per day in `backup_inventory`, WAL gaps ≤ 60 s, payload and key-inventory snapshots at each base position, nothing older than 7 days. Mutants: weekly base; 14-day rotation |
| V-17 | C-14.1-4 | T13's "configuration narrowing" names no field, so the quota and default-grant replay may never be exercised | T13(e): narrowing changes the processor list, quota and default grant; assert all three after restore. Mutant: quota not replayed |
| V-18 | C-6.1-3 | "Authorization first" ordering: no stimulus where a later check would produce a different error | GRANT-1: a default-grant session sends `correct` on a readable direct-entry record, with a stale `expected_revision`, otherwise valid arguments and a fresh `request_id` → `forbidden`, with no current revision disclosed, not `revision_conflict`. `close_coordination` by a non-author stays a recorded conflict (X30), not a refusal. Mutant: revision check before authorization |
| V-19 | C-6.2-5 | Digest membership of each logical field; exclusion of page token and transport (RETRY-1 varies one argument and the delivery context) | RETRY-1: vary kind, key choice, value, due, supersedes, decision and declarations one at a time → `idempotency_conflict`; vary continuation token and transport → same result. Mutants: `due` left out of the digest; page token included |
| V-20 | C-6.2-8 | Error results of non-logged mutating calls are never retried | RETRY-1: `save_note` refused `quota_exceeded`; raise the quota; retry with the same `request_id` and arguments → stored `quota_exceeded`. Mutant: result records only for logged operations |
| V-21 | C-4.4-9 | Absence of `curate` is never observed (T25(a) and GRANT-1 touch `manage` only) | GRANT-1: a default-grant session supersedes a direct-entry coordination record → conflict, no supersession; `explain_access` shows no `c` or `m`. Mutant: default grant `rwc-` |
| V-22 | C-12.1-22a | The `curate`-holder branch is not stimulated | T55: the owner, by direct entry, supersedes an agent-authored record → supersedes, no conflict. Mutant: author-only rule |
| V-23 | C-12.1-2 | The four criteria (normalized equality, edit distance ≤ 2, shared tokens, embedding ≥ 0.85) are not each stimulated, and there is no near-miss negative | T55: one key pair per criterion, plus negatives at edit distance 3 and similarity 0.84. Mutants: one criterion dropped; distance ≤ 3 |
| V-24 | C-4.3-2 | The "otherwise a new one" branch (unknown key; key of a closed session; conservative binding) is never asserted | T63: per-session binding, unknown `session_key` and a closed session's key → new distinct `session_id`. Mutant: reuse the principal's last session |
| V-25 | C-4.3-4, C-13.3-2 | Fork-joins-parent and per-session exactness exist only in I-1, which falls back to the conservative binding if P-4 does not bind per-session | Contract case under a test profile binding per-session identity: release to parent, write from fork → edge covers the parent group; an unrelated session's write does not. Mutant: fork gets a new group. Otherwise mark conditional |
| V-26 | C-4.3-6 | No membership change is stimulated (X23 only attempts an `UPDATE`); the row's own "was" gap remains | In that case: fork joins at position p; history row `(fork, g, p)`; an edge before p excludes group releases after p. Mutant: membership overwritten in place |
| V-27 | C-5.1-6 | Watermark and epoch tokens (`index_watermarks`, `min_position`) are never tampered, foreign or expired | X7: bit-flip an `index_watermarks` token used as `min_position`; another principal's; one after 24 h → refused without content. Mutant: watermark as a plain integer |
| V-28 | C-5.2-13, C-12.2-3 | "Latest per task" needs two checkpoints of one task; COORD-1 and T63 save one | COORD-1: c1, c2 for task T and c3 for task U → continuation of T returns c2 plus changes since c2; `checkpoint_index` = {c2, c3}. Mutants: first kept; one row overall |
| V-29 | C-8.2-10 | No oracle asserts no acknowledgement at `capture.after_commit_before_rename`; mirror-durability ordering is not stimulated | C-2: assert no ack frame before the crash; delay the mirror ack by proxy → ack withheld until it. Mutants: ack before rename; ack before mirror |
| V-30 | C-9.2-5 | "Exact flat index" and the pinned model are unchecked (X27 checks windows only) | X27: production top-50 = brute-force cosine over stored eligible embeddings; model hash in processing record = pinned. Mutant: HNSW index |
| V-31 | C-9.2-7, C-9.2-8 | Rule extraction as UPMS processing; F1-man runs embedding and language-ID jobs only | F1-man: E2 extraction over an F-TAG event → manifest before input; E2 rows carry M plus input classes and `embargo`. Mutant: E2 rows untagged |
| V-32 | C-10.3-8 | Each baseline key (task scope, priority, freshness/open obligation, BM25) not separately decisive in X16's unspecified fixture | X16: fixture where each key alone orders one adjacent pair. Mutants: each key dropped; RRF |
| V-33 | C-10.5-15 | "Skipped parts" text never stimulated; classes above `recall` not each run | T160: `recall`, `explanation`, `decision_basis` with one segment skipped → text carries status, skipped part, gaps, scope note. Mutant: skipped parts dropped from text |
| V-34 | C-10.6-1 | Branch class cap < 2 s is never exercised | T166: test class cap 0.5 s on a 1 s plan → stops at 0.5 s. Mutant: constant 2 s |
| V-35 | C-10.10-12 | No direct-entry read is ever made over the agent bounds | New: `upms search` by direct entry returning more than 8,000 reference tokens, with the task allowance spent → full result, no `budget_limited`, still within the class's page and execution limits (30 items, the engine cap), which direct entry keeps. Mutant: the command line applies the agent bounds |
| V-36 | C-11.1-7 | Only deletion control lines; correction, suppression, redaction, permission and grant-change lines are not stimulated | X21: one control of each kind → one line each, by opaque identity and kind. Mutant: grant changes omitted |
| V-37 | C-16-3, C-16-3a | Reserve max(2 GiB, 20%) is not discriminated | X25: allocation 20 GiB, free 3 GiB → `disk_reserve`; allocation 5 GiB, free 1.9 GiB → `disk_reserve`. Mutants: constant 2 GiB; `min`; run on a host directory with no quota or dedicated volume, so that only `upmsd`'s own enforcement applies |
| V-38 | C-11.1-2 | Value, author, source class and due on each line not asserted | T55: field-by-field compare with the reference projection. Mutant: author dropped |
| V-39 | C-11.1-8 | A/M text quoted with its class not asserted | T64: A and M events in L0 carry class labels. Mutant: label omitted |
| V-40 | C-11.3-2 | Whole-hub branch (affected lines unidentifiable) not stimulated | T56: gap including a `projection_version` change → whole hub stale and partial. Mutant: only identified lines marked |
| V-41 | C-8.1-5 | Quote-of-user→R, web page→X, undeclared connector→X marks not stimulated | T64: three more marked spans → R, X, X. Mutant: mark table without `web_page` |
| V-42 | C-8.3-2 | No spans engineered on both sides of 0.8 | ML-1: texts with recorded confidence 0.7x and 0.9x → `und` and a tag. Mutant: threshold 0.5 |
| V-43 | C-9.1-2 | NFC not stimulated | X16: NFD "école" indexed, NFC query "école" matches original bytes. Mutant: NFC skipped |
| V-44 | C-9.2-1 | Lineage and history on E0 with a stale serving plane | HIST-1/H1-anc: indexer and projection paused; correct and add a descendant → history and lineage include them at once. Mutant: traversal via index |
| V-45 | C-9.4-1 | X23's oracle asserts refusal only for the cyclic edge and the deleting edit | X23: insertions without `link_ref` and without `basis` each refused. Mutant: link optional |
| V-46 | C-10.7-1 | Breakdown by scope, month and kind not asserted | T159: 3 months × 2 kinds, each cell vs reference. Mutant: month dropped |
| V-47 | C-10.8-4 | `get_evidence` renderings and declarations not asserted | HIST-1: note with a rendering and declarations → both listed. Mutant: renderings omitted |
| V-48 | C-10.8-7 | `expand`, `get_context` and `get_overview` missing from X9's `release.before_commit` list | X9: add them → `release_unavailable`, nothing written. Mutant: `expand` without a release record |
| V-49 | C-10.10-5 | Atomic task draw-down at its boundary | T17: a task with 10 reference tokens of allowance left and two concurrent calls whose content needs 8 each → exactly one releases content, the other gets the envelope alone. Mutants: draw-down after send; per-call check without a shared balance |
| V-50 | C-10.6-5 | Per-`task_ref` independence not stimulated | X20: exhaust T1's budget; T2's plan still escalates. Mutant: per-session budget |
| V-51 | C-5.1-2 | Reuse after deletion not stimulated (X30 checks after restore) | X30: purge message M, re-capture the same `source_message_id` → new IDs. Mutant: ID derived from ingestion identity |
| V-52 | C-5.2-5 | `present` and `not_required` never read | X1/T64: read `declarations_state` → `present` (agent with declarations), `not_required` (direct entry). Mutant: direct entry `missing` |
| V-53 | C-5.2-8 | Replacement revision's frame unchecked | FRAME-1: correct an event → one frame per revision. Mutant: frame per logical ID |
| V-54 | C-5.4-2 | Barrier rows across an interrupted migration not asserted | T16(a): hold a barrier before `migration.mid_batch` → still blocked after resume and rollback. Mutant: barriers rebuilt empty |
| V-55 | C-6.4-1 | `get_history` read-your-writes not stimulated | X28: outbox paused; correct → `get_history` shows it at once. Mutant: history from projection |
| V-56 | C-7.1-1 | Union is unobservable: only one entry can match any principal in this slice | Reclassify `not-testable` with that reason, or make a service principal match `other` |
| V-57 | C-12.6-14 | Only one allowed canceller, actor unspecified | BULK-1: cancel one deletion by the requester session, another by direct entry. Mutant: direct entry refused |
| V-58 | C-12.6-18 | Intermediate state order not observed | T84: poll with failpoints → `requested, serving_blocked, purging, purged_live, complete`. Mutant: skip `serving_blocked` |
| V-59 | C-13.2-4 | No normal completed send followed by a barrier | T02: complete a read → right `sent`; barrier acknowledges in target. Mutant: `end_send` ignored |
| V-60 | C-13.2-11 | Size bound of a send-owner write, content and envelope together | X15: each send-owner write ≤ its content bound plus 256; at a zero allowance the write is the envelope alone and nonempty; with content exactly at its bound the envelope is still written in full. Mutants: unbounded write; the whole write capped at the content bound |
| V-61 | C-14.4-7 | "Cannot be read" branch not stimulated | X17: unreadable idempotency row → scope contained. Mutant: unreadable treated as absent |
| V-62 | C-14.4-16 | Cut and log position applied not asserted | T13: assert `backup_position` and `log_position_applied`. Mutant: fields null |
| V-63 | C-17-2 | "Attributed" not asserted | CONF-1: revision names its author. Mutant: unattributed revision |
| V-64 | C-19-1 | Mutation tools' JSON plus text not asserted (T160 covers reads) | X13: every tool returns both. Mutant: `save_note` JSON only |
| V-65 | C-19-13 | `upms_deletion_status` grant check not stimulated | GRANT-1: status of another session's deletion → refused. Mutant: no check |
| V-66 | C-20-1 | Existence inspected; mapping of `overview`, `context`, `history`, `set-permissions`, `config`, `backup` unasserted | X23: invoke each command once and assert the operation recorded. Mutant: `history` mapped to `search` |
| V-67 | C-3.1-2 | Running workers' actual DB role is not inspected (S-1 tests the role itself) | S-1: `pg_stat_activity.usename` of live worker connections = `upms_worker`. Mutant: worker given the `upms_core` DSN |
| V-68 | C-3.2-6 | Ownership by the service account not inspected (S-7 checks mode only) | S-7: directory owner UID = service account. Mutant: 0700 directory owned by the login user |

### 4.10 Obligations added to the inventory in 1.3

Obligations of the D4 specification that Appendix B lacked. Each has a row N-k in Appendix B; testable ones have the case below.

| Case | D4 § | Obligation | Case or repair |
| --- | --- | --- | --- |
| W-1 | §22 | Every dependency pinned by version and hash at implementation | New S-9: lockfile hashes for every Python package, jieba dictionary, e5 weights, ONNX Runtime, lingua models, PostgreSQL/KMS/`age` binaries; build refuses an unhashed dependency. Mutant: one unpinned package |
| W-2 | §22 | A dependency change reruns the evidence that depends on it | §7 records each case's dependency hashes; the gate tool refuses a record whose hashes differ from the build. Stimulus: bump one hash. Mutant: stale record accepted |
| W-3 | How to read; §22 | Replacing an initial default reruns dependent evidence | Same mechanism, keyed by configuration revision in the §6.5 freeze record |
| W-4 | §12.6 surfaces; §23 "logging (content-free)" | Content-free logs: no daemon, worker or MCP log or stderr holds payload | S-6: after the full suite, scan every log for fixture plaintext, names and low-entropy hashes. Mutant: debug log of query text |
| W-5 | §7.3 | No session can hold `manage`, even through owner widening | GRANT-1: `upms set-session-grant` adding `manage` → refused, grant unchanged. Mutant: accepted |
| W-6 | §12.1 step 1 | `key_choice` branches: `reuse{key_id}`, `supersede{revision}`, `new{label, language}` | T55: one second call per branch → key reused; supersession; registry entry with `labels{lang}`. Mutant: `new` drops language |
| W-7 | §12.1 step 1 | Second call accepted only with an offer whose every page was released to the caller | (a) A session presents a `key_offer_ref` issued to another session, whose pages were never released to it → refused, nothing committed; (b) a forged or tampered reference → refused, nothing committed; (c) a session presents its own reference before the offer's last page was released → refused, nothing committed; (d) after a successful second call, an exact retry with the same `request_id` and logical arguments (the same reference) with content allowance available → the first result, with no duplicate record (D4 §6.2, X28). D4 defines no single-use rule for offers, so reuse under a different request is not asserted either way. Mutants: unchecked reference; offer validation placed before the idempotency check, refusing the retry |
| W-8 | §5.2 `control` | Control transitions validated by the core, asserted only where D4 defines the refusal | (a) A scheduled bulk deletion: a fresh `cancel_deletion` (new `request_id`) by the requester's session at or after its `execute_at` → `deletion_too_late`, the deletion proceeds and its barrier commits (D4 §12.6, §18); (b) a second scheduled bulk deletion cancelled before `execute_at`, then an exact retry of that successful call (same `request_id` and arguments) → the first result, `cancelled`, with no second control and no other effect (D4 §6.2); (c) `correct` with a stale `expected_revision` and a fresh `request_id`, by a principal that may read and correct the target → `revision_conflict` with the current revision, nothing committed (D4 §6.2). D4 defines no refusal for lifting a non-suppressed item, for cancelling a cancelled deletion under a new request before `execute_at`, or for correcting a retracted event revision (D4 §12.3 appends a replacement with `prior_revision`), so none of these is asserted either way. Mutants, one per branch: late cancellation accepted; the retry treated as a new cancellation; the revision check skipped |
| W-9 | §11.1 | Hubs project only explicit records; nothing unprocessed presented as known | T46: unindexed span and unprocessed event → absent from known lines or marked unprocessed. Mutant: hub line from an unprocessed span's extraction |
| W-10 | §6.1 | The write transaction checks barriers and dependencies | Two trajectories, each otherwise valid (key offer completed, declarations present, exposure resolvable): (a) `record_coordination` with `supersedes` naming a revision under an acknowledged deletion barrier → refused `not_found_or_unauthorized` (§7.2), nothing committed; (b) a `recorded` decision whose basis revision is under an acknowledged deletion barrier → refused `basis_invalid{absent_or_unreadable}`, identical to the refusal for an absent basis (D4 §12.1 check 1, X19). Mutants: barrier check skipped on writes; the basis refusal distinguishing barred from absent |
| W-11 | §6.2 | Every mutating call carries `request_id` | Call without one → refused, nothing committed (D4 names no code: route the gap to D4) |
| W-12 | §8.2 step 5 | Capture commit is one transaction: event, spans, frame, declarations, edges, key-inventory row, epoch, outbox | X29: `commit.mid_canonical_transaction` during a capture → none of them present. Mutant: spans in a second transaction |
| W-13 | §8.2 step 4 | Object and its directory fsync'd before commit | Syscall trace of a capture shows `fsync` on file and directory before commit; mutant: no directory fsync |
| W-14 | §8.2 step 4 | Staged under a run-owned name | C-2: two concurrent runs never share a staging name; cleanup removes only expired runs |
| W-15 | C-12.1-10 split; §12.1 check 1 | A decision citing a withdrawn or retracted basis is **accepted**, which needs no D-123 (only the label does) | X19: retract basis B, then record a `reported` decision on B → committed. Mutant: refused |
| W-16 | §10.1 | `mutating_command` used only by deletion and changes | `search{consequence_class: mutating_command}` → refused. Mutant: accepted |
| W-17 | §10.6 | In this slice `T` counts only query-embedding tokens | X31(b): plan's `T` equals the embedding tokenizer's count. Mutant: counts returned text |
| W-18 | §16 disk row | `upmsd` enforces the allocation against its data directory's measured size, with or without a host quota | On an ordinary directory with no host quota or dedicated volume, with an allocation of 12 GiB (reserve 2.4 GiB) and 8 GiB used at the start: concurrent captures, indexing, embedding and purge rewrites grow the directory toward the reserve boundary → nonessential ingestion stops at the boundary, work admitted before it is accounted for, barriers and purge continue, and the measured size never exceeds the allocation. A separate run with a 2 GiB allocation, whose reserve is the whole allocation, refuses nonessential ingestion at once. Mutants: a static free-space check on the host volume only; enforcement that relies on a host quota |
| W-19 | §3.1 | `upms-mcp` and `upms` own nothing durable | File-write trace of both during a session → no files outside temp. Mutant: local cache file |
| W-20 | §3.1 | `upmsd` serves one Unix-domain socket and no network listener | List listening sockets of all four processes. Mutant: TCP debug port |
| W-21 | §1.2 | Non-goal surfaces (sharing, import/export, groups, team overviews, deletion markers) not exposed | S-3 and X23: no such tool or command |
| W-22 | §1.1 | Every core §16 and R17 acceptance obligation is mapped to executable cases | Documentary; checked by review against §8 |
| W-23 | §9.1 | A query is analyzed in each language its text is tagged with | X16: mixed "部署 deployment" query matches zh-only and en-only spans. Mutant: first language only |
| W-24 | §15; §2 Unit | Payload bytes shared only within one unit | T154: the two F-DUP units have distinct payload objects. Mutant: content-addressed object |
| W-25 | §10.9 | Query-analysis cache keyed by `(text, version)` | T146: after a version change, the cached analysis is not reused. Mutant: key on text |
| W-26 | §21 | Every other D1 §11 beyond-deliverable surface is not built | Review checklist against D1 §11 |
| W-27 | §23 | Simplifications rechecked against §14.2 latency in qualification | I-5 plus F-ENV latency for the exact similarity index and single database |
| W-28 | §24 R-10 | Without a bound data replica, node-loss durability is not claimed | `upms status` and the evidence record show the node-loss row unclaimed on a one-node test instance. Mutant: claim shown |
| W-36 | §5.1 | Commit position is a 64-bit integer | X23: column type inspection |

### 4.11 Cases for the context modes (core 6.25 T169 to T173)

| Case | Parent | Stimulus | Assertion | Mutant |
| --- | --- | --- | --- | --- |
| CM-1 BOUND-1 | Core T169; D4 §10.5, §10.10 | Over one task: reads, content-bearing mutations, write acknowledgements, continuations, refetches and retries, with the allowance ample, nearly spent and spent; `max_content` smaller than any item; many items so that `next_calls[]` is long | Each response is content plus envelope; the envelope carries no memory text (an oracle checks it contains no span, rendering or evidence text), is at most 256 reference tokens and is present on every response; at a zero allowance the response is the envelope alone with `budget_limited`, counts and `next_calls[]`, also for a continuation, refetch and retry; the task's released content never exceeds its allowance; each envelope's `bounds` equal the independently known class limit, requested limit and remaining allowance, and its served `detail` equals the layer D4 §10.8's mapping requires (the requested layer where the read serves it, otherwise its fallback by the layer order); the release accounting equals the sum of every content part and envelope | Envelope omitted at zero; memory text moved into the envelope; envelope charged to the allowance |
| CM-2 REUSE-1 | Core T170; D4 §10.9 | A span released earlier in the same task and window is asked for again, by search, by `expand` and after the agent's code discarded it; then after a resume, a fork, a restart of `upmsd` and with the window state unknown | The span is sent every time; no reference ever replaces it (reuse is off for Codex); every refetch respects eligibility and the allowance | A reference returned for a span released in the same window |
| CM-3 ACK-1 | Core T171; D4 §10.10 | Every write (`upms_save_note`, `upms_save_checkpoint`, `upms_record_coordination`, `upms_close_coordination`, `upms_add_rendering`, `upms_correct`, `upms_suppress`, `upms_lift_suppression`, `upms_redact`, `upms_cancel_deletion`), first call and retry | The acknowledgement carries identities, status and counts, and none of the submitted text; its `C_ref` is 0 | Acknowledgement echoing the saved text |
| CM-4 MODE-1 | Core T172; D4 §10.10 | Call `reserve_context`; configure a runtime as assembled in the profile | `unsupported_in_slice`; the profile cannot enable assembled mode for an unqualified runtime, and every result follows tool-mediated bounds | Assembled mode enabled by configuration alone |
| CM-5 SIZE-1 | Core T169, T173; D2 1.11 §2, §10.7; D4 §10.10, §13.1, §22 | A mixed English, Chinese and code workload; a task with an orientation read, reads, content-bearing mutations, **acknowledgement-only writes**, retries of writes and reads, and envelope-only responses at a spent allowance; a transport tap captures every outbound result | Every outbound result has a release record or a size-only accounting entry whose `C_ref` and `E_ref` equal an independent re-tokenization of what the tap captured with the pinned tokenizer (name, library version, encoding hash); `X` per task computed from those records equals the oracle's sum over every captured result; `X_mod` is absent, since model tokens are not measured in this slice | Sizes from bytes or another tokenizer; `E_ref` omitted from `X`; acknowledgement envelopes omitted from the accounting |
| CM-6 LAYER-1 | Core §10.4.2 item 1; D4 §10.8 | Every read of D4 §10.8's layer table (`search`, `discover`, `expand`, `get_evidence`, `get_context`, `get_overview`, `get_history`, `explain_access`) without `detail` and with each of `index`, `excerpt` and `full` | Each read serves its table default without `detail`; with `detail`, the layer D4 §10.8's order requires: the requested layer where served, otherwise the largest served layer smaller than it, otherwise the smallest served layer, stated in the envelope (witnesses: `get_evidence` at `index` → `full`; `expand` at `index` → `excerpt`; `search` at `full` → `index`; `get_context` at `full` → `excerpt`; `explain_access` at `excerpt` → `index`); `get_context`'s result at each layer contains its hub, checkpoint and retrieval components (with a fixture whose retrieval hits occur in neither of the others); each layer's result has exactly the table's contents (for `index` on `search`, exact excerpts of at most 40 reference tokens and no other text; for `index` on `get_history`, no revision text); no unlabeled synthesis in any layer | `index` returning whole spans; a synthesized gist; `detail` accepted but ignored on one read (for example `get_history`); the fallback taking the next larger layer; `get_context` omitting retrieval at one layer |
| CM-7 SURFACE-1 | Core §10.4.2 items 5, 6; D4 §19 | List the MCP tools and prompts | All tool definitions together within 2,000 reference tokens; `upms_procedure` listed, within 1,000, stating the five steps of D4 §19; no tool `upms_reserve_context`; nothing pushed at session start | A tool definition set over budget; the procedure missing a step |
| CM-8 ORDER-1 | D4 §13.1, §6.2 | A write acknowledgement and an envelope-only response at a spent allowance: (a) with `account.hold_commit` stalling the size-only entry; (b) with `account.before_commit` failing it; then a retry of the same write | (a) the transport tap sees nothing for that call until the entry commits; (b) the caller gets `release_unavailable` and nothing else, the write's recorded outcome and result record are unchanged, and the retry returns the acknowledgement with its entry committed before send | Accounting appended after the write to the transport; a failed entry that changes the outcome |
| ENC-1 KEYED-1 | D4 §9.6, §15 | (a) Exact and phrase searches in English and Chinese over keyed E1; the same word indexed in two scopes; (b) a test build whose keyed hash is truncated to 8 bits, so that collisions occur; (c) the KMS unavailable; (d) an index key rotation; (e) embedding search with the cache holding all, part and none of the needed segments, then a barrier on a cached segment; a cache bound smaller than the segments needed; a segment held more than 60 s without a barrier, used repeatedly, with background refresh on and off, and with the KMS revoked after it was cached; a refresh whose decryption is stalled 50 s after its unwrap and the KMS revoked 1 s after the unwrap; a shutdown; (f) the core-dump limit and dumpability of `upmsd`, each `upms-worker`, `upms-mcp` and `upms`, read before the first key or content reaches each; (g) after the workload, enumerate every index, segment and hub key version and every copy of it (wrapper, cache, replica, backup) from the stores and the KMS, and compare with the key inventory; (h) E2 lookups of a file path, a URL, an issue reference, a date, a number with a unit, a code identifier and a coordination key; (i) index, segment and hub keys each used repeatedly for more than 60 s, with refresh denied by the KMS and allowed, then a barrier on a unit of their scope and a shutdown, reading the test-only key-cache introspection of `upmsd` and every worker throughout; (j) for every inventory row of each key kind, unwrap its `wrapped_key`; (k) rotate a scope's index key, use the old version until its last segment is retired, then rotate the backups; retire a segment and rotate the backups; supersede the scope's hub key, with a hub line still under the old version until it is rewritten under the new one; keep one backup holding an old-version segment, a retired segment and old-version hub lines; (l) read the complete output of the key-cache introspection of every process, in every encoding it supports, while keys of every kind are cached | (a) The same results as an unkeyed reference index; the two scopes store different keyed terms; (b) every true match still found, extra candidates only, no pruned segment that held a match; (c) lexical and structural routes reported unavailable for the scope, no plaintext fallback; (d) E1 and E2 rebuilt under the new version, old-version segments used only by plans of their version; (e) results equal across the cache states, timing reported for decrypted-on-demand segments, the affected segment dropped from the cache at the barrier; resident decrypted bytes never above the bound; every decrypted copy gone within 60 s of the unwrap that authorized it however often used, each later use preceded by a fresh unwrap that the KMS logs; with the KMS revoked, no copy decrypted under the key is used more than 60 s after revocation, the stalled refresh's decryption completing after its unwrap's deadline is discarded, and one completing before it is used only until that deadline; nothing decrypted left after shutdown; (f) for all four processes, `RLIMIT_CORE` is 0 and the process is non-dumpable before any key or content arrives; (g) every key and copy found is in the inventory and every inventory entry exists; (h) the same matches as an unkeyed reference, with the displayed text equal to the protected canonical field or payload; (i) no cached copy of any derived key is ever older than 60 s from its unwrap (introspection), a denied refresh leaves the key absent from the cache, the barrier removes the scope's index and hub keys and the affected segments' keys from every cache before the next release while their wrapped forms remain, and nothing is cached after shutdown; (j) each unwraps only through the KMS under its `scope_key_ref`, and no unwrapped key of any kind is in any table; (k) the old index-key version stays `live` while a segment of its version is published, becomes `retired` when the last is retired, and `destroyed` only when the last backup holding its segments rotates; the retired segment's key follows the same sequence; the old hub-key version stays `live` while a hub line under it survives, becomes `retired` after its last line is rewritten, and `destroyed` only when the last backup holding lines under it rotates; while the kept backup survives, none of these keys is destroyed; (l) the output has exactly the schema of D4 §15 (kind, key identity, version, unwrap time) and contains none of the fixture keys' bytes in raw, hexadecimal or base64 form | Unkeyed terms; a shared key across scopes; a plaintext fallback when the KMS is down; a cache surviving a barrier; an unbounded cache; access extending a copy's life; refresh without a fresh unwrap; crash dumps on in one front end; a derived key missing from the inventory; a broken E2 lookup; a derived key cached indefinitely while refreshed periodically; a derived key kept through a barrier; a derived key wrapped by the wrong key; a copy used after its unwrap's deadline; superseded versions of any derived kind, the hub key among them, left `live`; a derived key destroyed while a backup needs it; an introspection field carrying an unwrapped key while every metadata field and the production exclusion stay correct |
| HC-1 HOST-1 | D4 §16.1, §20 | (a) Fixtures of `/proc`, `/sys`, `/etc`, device numbers and a fake home for every row of D4 §16.1's table, each source present and absent, and every source a check reads (the swap table, power state, resume device, kernel command line, dump pattern, kdump flag, ptrace setting, account files, mount table, device names and dm identity, zram backing) also **denied** (permission removed) and **malformed** (empty, truncated, an unparsable row, a row with a field too many, including after the mount table's separator, a word where a number belongs or a number with a doubled sign, or an ill-formed identifier), each alone against otherwise valid and reassuring sources: a swap file and partition on a disk, on dm-crypt, on LVM over dm-crypt, on a device joining a dm-crypt and a raw device, with an unresolved slave; a partition reached through an alias node, a node whose name says nothing of its device, a node named `zram5` that is a disk partition, and a swap **file** named `zram0` beside a real zram device; zram without backing, with an unencrypted and an encrypted backing device, with absent, denied, empty and malformed backing; hibernation not offered, offered with no destination and no swap, unencrypted swap, encrypted swap or swap of unknown encryption, with an unencrypted, an encrypted, an unresolved and an alias-node destination, beside unrelated unencrypted swap; apport enabled, disabled and with its configuration unreadable, systemd-coredump with default storage, with `Storage=none` in a drop-in and with its drop-in directory unreadable, a discarding handler, a core-file pattern, kdump loaded, not loaded, not reported and malformed; `ptrace_scope` 0, 1, unreadable and malformed; a data directory on ext4 over a local disk, over NBD, RBD, LVM over NBD, an iSCSI disk and NVMe over TCP, over an unresolvable or unreadable device, with an empty mount source, on NFS, CIFS at an escaped mount point, `fuse`, `fuseblk`, `fuse.sshfs`, `fuse.gocryptfs` and an unrecognized type, under an NFS mount **stacked** over a local one at the same point and over an ancestor, under an ambiguous stack and a malformed mount table, and reached through a link inside an inaccessible directory; inside MEGA- and Syncthing-marked folders, outside any, and with a marker place that cannot be examined; client records present, absent, unreadable, at a profile-bound path, under relocated Codex and Claude Code roots and Antigravity's; backup configuration present, absent and unexaminable; administrators by named and by primary group, the owner alone, and unreadable or malformed account files; the data directory's disk encrypted and unencrypted; a non-Linux system; (b) start `upmsd`, restart it, and advance its clock past 24 h, then call `upms hostcheck`; (c) run the whole entry point, from interpreter start and including its imports, under a tracer that records every system call and denies any write except to the report's output and to the pipe from the check process to its supervisor, any rename, removal, mode or time change, process creation other than the one check process (threads are not processes), mount, swap or sysctl change, and any bytecode-cache write; this tracer is realized with `upmsd`, while the standalone tool's tests realize a weaker guard (patched Python file and process calls, and a before-and-after comparison of every file's mode, size, times and content), which is not this tracer; (d) make one check's input a stalled file (a FIFO no one writes), make another check raise an error, stop the whole check process (`SIGSTOP`, as native code holding the interpreter would), make a check answer only after the deadline, delay the supervisor across the deadline while results wait for it, make the validation of the first of a batch of results cross the deadline, send an over-long, an over-full and a deeply nested message under the size limit, send a result twice, send malformed syntax and each malformed decoded form (not an object, no findings, findings of the wrong type or empty, a finding of another check, an unknown level, a field of the wrong type, a warning without an action, an unknown check, an extra field), withhold the end signal's effect so the check process stays pending (in place of a destructive live kernel stall), with some checks unfinished and after every check has reported, and with the supervisor unable to start a thread for the wait while the check process runs normally, then run the check again once the retained process is collectable and once while it is still pending, and make the check process fail to start five times; (e) read `upms status`, `upms hostcheck` and `--json`, then introduce a new warning and a new unknown and run a direct-entry command twice; (f) call every agent-facing tool | (a) each fixture gives exactly the level and wording the table states, with absence, denial and malformed values told apart and none of the last two `OK`; the tool's unit tests implement these fixtures, as mapped source by source and form by form in `tools/hostcheck/TEST_MATRIX.md` (a test checks that every test it cites exists), and pass; `tools/hostcheck/mutants.py` first passes the unchanged checker through the same package assembly and invocation (the control), then each of its 50 planted mutants, named by the decision it breaks, is caught by the named tests it lists (a hang counts as caught; otherwise a catch needs the whole suite loaded, as many tests run as in the control, a behavioral test failing or raising inside its own body, the phase being tagged on each exception where it was raised (setup, body or teardown), and that same failure (test, kind and exception) recurring when the failing tests are rerun alone against the mutant while the same test's body runs to its end, without failure, error or skip, when they are rerun alone against the unchanged checker, each rerun running exactly the failing tests, so that the mutation, the only difference between those two runs, is what causes it; a module that fails to load, including one unittest reports as a synthetic failed test, a different test count, no recorded outcome, a failure only in setup or teardown, a failure of only the matrix test, a body failure that does not recur, or one whose test body does not run to its end against the unchanged checker (prevented by setup, a loader failure or a skip, or failing there too), is a harness failure, never a catch; at every run the classifier is itself checked on thirteen packages whose answer is known: an import failure, a syntax error, a missing asset, a setup failure, a teardown failure, a skipped body then a teardown failure, a one-time fixture failure inside a body with and without a mutant, a permanent fixture failure, and a recurring body fault whose unchanged-checker rerun fails in setup, all harness failures, and a real mutant, a real mutant followed by a teardown failure, and a checker exception, all catches; the retained run lists every failure with its kind, phase, exception and the last line of its traceback, and for each catch both reruns' tests run, bodies started and completed, and failures), and its run is retained with the bytes it ran against; (b) a check ran at each start, after 24 h and on demand; (c) no denied call is attempted and every check completes; (d) the checks ran in a process other than `upmsd`'s; `upmsd` serves within its normal start time; the report returns after the deadline counted from before the checks started by no more than the grace, the processing of one bounded message, building the report and any time the supervisor was not scheduled, whatever stalls; the stalled, stopped and late checks are `UNKNOWN` "did not finish", the failing check `UNKNOWN`, results sent before a stall are kept; results that reach the supervisor after the deadline, or whose validation ends after it, are rejected, in a batch too; the first of two results is kept; every malformed, over-long, over-full or over-nested message is ignored without taking a check's place, and the results before and after it are kept; a stopped check process that is ended is collected within the grace, and one whose end stays pending does not hold the report, which carries a separate pending note even when every check reported; when no thread can be started for the wait, the findings are kept, the note says collection is retried, the next run itself collects the retained process once it is collectable, and does not wait for one still pending; a start failure gives every check `UNKNOWN` and, repeated, leaves no descriptor open; (e) status shows the counts, summaries **and actions** of warnings and unknowns; every warning and unknown has an action; the new warning and unknown are noticed once each; `--json` carries the checker's digest, runtime version and time; the log holds only check names and levels; (f) no result carries a finding | A check that gates start; `UNKNOWN` reported as `OK`; an empty or malformed value, a truncated table or an unparsable row read as safe; stored user crash dumps, or hibernation with unencrypted swap, reported only as information; a network block device under a local file system taken for a local disk; a valid empty mount source rejected; a result accepted after the deadline, including one validated across it, or when malformed or over-long; a report held by a pending check process, lost when the wait cannot be arranged, or silent about a pending process; a resource left by a failed start; a device identified by its name; a hidden mount judged; a path resolved past an access failure; an encrypted sibling counted for the whole device; zram assumed RAM-only; hibernation judged by other swap; a FUSE type exempted; a check that writes, writes bytecode or runs a command; a deadline per check or after launch; a warning or unknown without an action; findings in an agent-facing result; a periodic check missing |

## 5. Integration cases with the bound Codex build

| Case | Establishes | Pass |
| --- | --- | --- |
| I-1 Session identity | Probe P-4's finding holds in the running integration: resume and compaction keep `session_id`; separate sessions differ; forks join their parent's group | As bound in the profile; otherwise the conservative group binding is used and the case checks it |
| I-2 Release before send | Through the real Codex client: (a) with `release.before_commit` making the release-record commit fail, no tool output reaches the model; (b) with `release.after_commit_before_send` stalling a committed release while a barrier on its item commits, the resumed send produces no tool output | (a) Codex shows `release_unavailable` only; (b) Codex shows `release_revoked` only; both failpoints are shown to have fired |
| I-3 Declarations share | Over the qualification sessions, the share of captured agent turns without declarations | At most the bound share (R15: 1%, a proposed value until the owner sets it) |
| I-4 Capture coverage | Under the bound capture option, what fraction of turns UPMS captures, and that the reported capture gaps match | Reported gaps equal measured gaps |
| I-5 Release-record latency | Commit latency of release records and barrier acknowledgements with the real off-site target | Within core §14.2's targets (retrieval p95 ≤ 500 ms warm excluding remote inference; barrier acknowledgement ≤ 2 s) |
| I-6 Tool-mediated operation | Through the real Codex build, over scripted tasks, whether UPMS's side of core 6.25 §10.4.2 holds in the running integration: every result's content within its bounds and its envelope present, no memory text in any envelope, each task's released content within its allowance, the `upms_procedure` prompt listed, all UPMS tool definitions within 2,000 reference tokens and the prompt within 1,000, and context cost reported (D2 1.11 §10.7: `X`, `n_call`, `n_comp` from Codex's session records where readable, otherwise `unknown`, and `S`) | Every bound holds on every observed result and task; any envelope carrying memory text, any task over its allowance, or a compaction count reported as zero where it was unobserved fails the case |

## 6. Studies after the contract cases pass

### 6.1 Comparative evaluation (core §15.2)

- **Design frozen at Gate 0, values after calibration** (D-122): corpus generator, rubric, judge and harness identities, randomness and repetition plan, baselines B0 (source-preserving lexical retrieval), B1 (hybrid transcript chunks) and B2 (full history where it fits), the answer model and matched budgets.
- **Episodes:** 200 synthetic continuing-project episodes, 100 for development and 100 held out, with at least 10 held-out episodes in each of update and correction, temporal reasoning, scope isolation, continuation, absence and abstention, team coordination (the slice's single-author form), cold-start orientation and multilingual or mixed-language work, in English and Chinese (D-121).
- **Primary outcome:** paired task completion at a fixed declared context budget, with the exact source, permission, modality and lifecycle correctness rubric. **Gate rule:** at least one preregistered continuity or recall outcome improves with a paired 95% interval excluding zero, no mandatory invariant fails, and material task-success regressions exceed neither the preregistered 5-percentage-point margin nor its uncertainty bound; otherwise inconclusive, never relaxed after results (core §15.2).
- **Context cost** (D2 1.11 §10.7): for every evaluated task, `X`, `n_call` and `n_comp` (from Codex's session records where readable, otherwise `unknown`), and `S` for each condition, reported beside the outcomes; a claim that a variant releases less memory text or causes fewer compactions is made only as §10.7 allows.
- **Adjudication:** humans review every consequential authorization or attribution failure plus a stratified 20% sample of other held-out judgments; a model judge is validated against that sample, and disagreements are resolved visibly (core §15.2). All variants, failures, post-outcome changes and held-out reuse are recorded.

### 6.2 Rate qualification (D2 1.11 §10.6)

- **Calibration** on development episodes and queries only: tune the D4 parameters marked initial default where D2 lets them vary (similarity `k`, BM25 parameters, segment size within its bound), fit the cost model per plan family (at least 20 measured pairs before fitting, 100 before stating intervals, D2 §7.2), and measure each class's rates. The owner then sets the values of D2 §§7.3 and 10.3, the attempt schedule and the claims (§6.5).
- **Qualification** under D2 §10.6: one lineage of joint, all-or-nothing attempts; one counted request per class per independent episode; the populations of D2 §10.6's table; one-sided exact bounds at the attempt's level; sizes from D2 §10.6's table at the owner's limits, planning for one indicated request.
- **Classes in this slice:** `orientation`, `recall`, `explanation` and `decision_basis` (as retrieval for a decision basis; no decision is validated in this slice), and `mutating_command` for deletions and corrections. Wrong-target rate for mutating commands is a per-case structural check (T153, D2 §10.6).

### 6.3 Planted-fact episodes and oracle isolation (D2 §9.1)

- **Generator:** a versioned, seeded program builds continuing-project episodes in English, Chinese and mixed, plants facts (decisions, commitments, corrections, deletions, renamed identifiers, cross-language mentions), and writes questions with their correct answers at generation.
- **Oracle-only material:** answer keys, planted-fact manifests, seeds and adjudication records live in a separate store that `upmsd`, the scripted agent and the answer model cannot read; the harness passes the product only the episode's product-visible material. The evidence includes a **leaked-key negative case**: a key deliberately placed in product-visible material, which the harness must detect and which voids the affected episodes.
- **Audit:** a person audits a random sample of each generator version's episodes (initial default 50, at least one per class and per pilot language) for wrong, ambiguous or leaked answers; a failed audit voids that version's episodes until fixed and re-audited (D2 §9.1).

### 6.4 Adjudicating `k*` (D2 §10.1): maximum, not maximal

`k*` is the largest number of parts that **one** response can settle correctly and grounded within the request's effective budget, **all components shared**. Costs are not additive across parts: parts can share evidence, and one retrieval can serve several. The rubric therefore reasons about joint responses, never per-part costs:

1. **Parts and evidence bundles.** Fix the `n` parts. For each part, list the alternative **evidence bundles** that settle it (sets of spans and records, each bundle sufficient), from the planted-fact key where the episode has one, otherwise by exhaustive search of the eligible corpus.
2. **Joint cost.** The cost of a candidate response is computed on the **union** of the bundles it uses, with shared spans counted once, plus the answer text for the parts it settles: returned context measured with the profile's tokenizer, and internal tokens as consumed. Engine time depends on the **retrieval construction**, not on the bundle: the same bundle can be reached by a slow broad plan or a fast plan over exact identifiers.
3. **Witness.** A subset `S` of parts is shown feasible only by a witness: one response, with its retrieval run on the product within the effective budget, that settles exactly `S`. For each bundle combination the adjudicator tries the **exact-identifier construction first** (plans over the bundle's record and span identifiers, which the reference budget lets the adjudicator know), then others. A failed witness invalidates that witness only.
4. **Search.** For `n ≤ 6`, try subsets from the largest down. For `n > 6`, solve an exact integer program over bundle choices with span-level variables (so shared spans are counted once) for the returned-context and token components, take its optimum as the next candidate and build witnesses for it as in step 3; a candidate is set aside only when every construction tried for it failed, and that never counts as a proof (step 5).
5. **Proof of a larger subset's infeasibility.** A larger subset is excluded only by: no answer to one of its parts exists in the eligible corpus; or every combination of bundles covering it exceeds the returned-context or token limit on the union, shown by the integer program's infeasibility. These bounds hold for every construction, since any response must return the spans it cites. **Engine time never proves infeasibility**: a larger subset whose only obstacle is that the constructions tried exceeded the engine cap leaves `k*` **unknown**, with the best witness recorded as a lower bound (D2 §10.1: an unknown `k*` is never zero).
6. **Validation.** Before qualification the rubric is run on fixed counterexamples: seven parts sharing one 100-token fragment within a 107-token allowance (`k* = 7`, not 1); parts with alternative bundles of different cost; and one bundle reachable both by a broad plan that exceeds the engine cap and by an exact-identifier plan within it (`k*` counts it). A rubric that returns the wrong `k*` on any of them is not used.
7. **Second adjudicator.** A second adjudicator re-derives `k*` for a stratified 20% sample; disagreements are resolved visibly and reported as uncertainty.

### 6.6 Study procedure (frozen at Gate 0)

D-122 freezes "the procedure (what gets measured and how), not the values" at Gate 0. This section is that procedure; the identities and values marked *at freeze* are recorded in the freeze record (§6.5) after implementation and calibration, before any qualifying measurement.

**Episode generator.** A versioned, seeded program builds each episode as a simulated continuing project:
- a span of 14 to 56 simulated days (uniform), with 10 to 40 planted facts (uniform), each a decision, commitment, blocker, ownership claim, interface agreement, correction, deletion, renamed identifier or cross-language mention, and three distractor events per planted fact;
- languages: 40% of episodes English, 30% Chinese, 30% mixed Chinese–English, drawn independently per episode;
- each episode covers one to three of core §15.2's categories, drawn so that the held-out set meets the category minimums (at least 10 per category), with overlap recorded;
- sessions, turns and saves generated as the bound capture path would record them.

**Questions.** One question per covered category, written by the generator with its parts, consequence class and answer key; questions whose correct answer is that the memory does not contain it (absence and abstention) make up at least 10% of each category.

**Systems and budgets.** UPMS and the baselines B0 (source-preserving lexical retrieval over the same corpus), B1 (hybrid transcript chunks) and B2 (full history where it fits; non-applicable cases reported), each feeding the same answer model at the same declared context budget (*at freeze*: answer model identity and budget).

**Scoring rubric.** Each part is scored by the judge as `correct_grounded` (correct, citing a span that supports it), `correct_ungrounded`, `wrong`, `abstained` or `correct_abstention` (the key says absent and the answer says it cannot find it), applying the exact source, permission, modality and lifecycle checks of core §15.2. A question is **completed** when every part is `correct_grounded` or `correct_abstention`.

**Repetition.** Each episode and system is run three times with fixed, recorded answer-model seeds; the episode's completion score is the mean of its three outcomes.

**Analysis.** The **single preregistered primary outcome** is the paired difference in mean completion, **UPMS minus B1**, over held-out episodes, with a 95% bias-corrected and accelerated bootstrap interval over episodes (10,000 resamples, fixed seed). The gate's improvement condition holds **only if the interval's lower endpoint is strictly above zero** (core §15.2: "improves with a paired 95% interval excluding zero"); an interval entirely below zero is a decrease and fails, and an interval containing or touching zero is inconclusive. Comparisons with B0 and B2 and per-category results are secondary and descriptive. **Regression condition:** for each category, the upper end of the 95% interval of B-best minus UPMS completion must not exceed 5 percentage points, where B-best is the best baseline in that category. If the sample cannot establish the rule, the result is inconclusive and a new evaluation is specified (core §15.2). **Validation of the analysis:** before freezing, the analysis code is run on fixed synthetic results with a known positive effect, a known negative effect and no effect, and must return pass, fail and inconclusive respectively.

**Judge validation.** Humans score every consequential authorization or attribution failure and a stratified 20% sample of other held-out questions; the model judge is used only if its agreement with the human sample meets the owner's limit (*at freeze*), and disagreements are resolved visibly (core §15.2).

### 6.5 Freeze record

Before the first qualification attempt, one record names: the D4 and evidence specification revisions, the profile revision, the build hashes, the configuration revision, the generator versions and seeds, the rubric, the judge, the owner's values, the attempt schedule, the declared class sets and claims (including any per-language claim), and the populations and sizes. A later change is a new plan in the same lineage (D2 §10.6).

### 6.7 Declaration correctness (D2 §9.2; annex R18)

D2 §9.2 requires "the rate of wrong declared referents in agents' writes, measured on a sample", and annex R18 names "Missing and wrong-referent rates for the Codex integration" for Gate 1a-core. Missing declarations are I-3. Wrong referents are measured as follows:
- **Sample.** A random sample of agent writes with declarations from the qualification sessions, stratified by language (English, Chinese, mixed), drawn after the sessions end; its size and seed are recorded in the freeze record (*at freeze*).
- **Reference.** For each declared mention, two adjudicators independently establish the intended referent from the session's context and the memory's records, without seeing the declaration; disagreements are resolved visibly; a mention that stays ambiguous after resolution is counted as ambiguous, not as right or wrong.
- **Report.** Counts and denominators of correct, wrong and ambiguous referents per language, the adjudicators' disagreement rate, and the one-sided 95% exact bound on the wrong-referent rate. No acceptance threshold is set here: a limit, if any, is the owner's (D-120, D-122). Wrong but readable declarations stay accepted as authored records (T150).

### 6.8 Retrieval measurements (D2 §§9.3, 14)

D2 §9.3 requires, "for held-out questions with exhaustive relevance judgments over a bounded corpus", plan fidelity, passage recall `R_pass` of exact routes alone and with similarity proposals, and supported-answer error; D2 §14 requires their measurement hooks. They are measured as follows, separately from task completion (§6.6):
- **Corpus and questions.** A held-out subset of the planted-fact episodes, each bounded to at most 2,000 spans, with its questions (§6.6); subset size and seed *at freeze*.
- **Relevance reference.** For each question, every span of the episode is judged relevant or not by two adjudicators, independently and without seeing any system's output, starting from the planted-fact key; disagreements are resolved visibly, and the disagreement rate is reported. The reference is oracle-only material (§6.3).
- **Plan fidelity:** the share of relevant spans that the compiled plan's exact routes match, by executing the recorded plan with the reference matcher (§2.2), so that compiler misses are separated from execution defects (T145 covers execution).
- **Passage recall:** `R_pass` of the exact group alone, and of the exact and similarity-only groups together, against the relevance reference, before pagination and within the plan's budget; both reported with their counting unit (spans) and versions.
- **Supported-answer error:** every statement of every answer is checked by an adjudicator against the spans it cites; the share of statements whose cited spans do not support them is reported per class. Deterministic grounding failures (a statement without a citation) remain per-case failures of T160 and are not averaged into this rate.
- **Report** counts, denominators, versions and per-language breakdowns; no acceptance threshold is set here (D-120, D-122).

### 6.9 Coordination-record capture (core §16)

Core §16 requires the matched evaluation "with coordination-record capture measured, not assumed". Turn capture (I-4) is a different quantity. It is measured as follows:
- **Reference acts.** The episode generator plants **coordination acts** in the conversation it plays through the bound integration: a decision, commitment, blocker, ownership claim or interface agreement stated by the simulated user or arising in the task, each with its kind, key and value in the oracle-only key.
- **Observed records.** After each episode, the explicit coordination records the integration actually entered (`record_coordination` through the real agent and MCP tools) are read from the canonical store.
- **Matching.** An adjudicator matches each reference act to at most one record by kind and meaning, recording: captured with the right key; captured under a different or new key; captured with a wrong value or kind; not captured; and records with no reference act (spurious).
- **Report** the share of reference acts captured, by kind and language, with denominators and the confusion counts above; no threshold is set here.

## 7. Evidence records

Every executed case records `(subject, property, oracle, result, limitations)` with the build hashes, profile revision, configuration revision, fixture seeds and the mutant results. A case whose mutant passed, whose failpoint did not fire, or that did not run is reported as a gap and blocks the gate.

**Clause mutation run.** At Gate 1a-core, for every Appendix B row marked `covered` or `structural`, the build is mutated to remove that clause's enforcement (or, for a structural row, to violate the inspected property) and the row's cases are run against it; where a row lists several duties, each duty is mutated separately. A mutant that survives is a gap **of this specification**, recorded against the row, and blocks the gate until a case is added or corrected. **What this checks:** that each inventoried duty has a discriminating case. **What it does not check:** whether the inventory is complete; an obligation with no row is never mutated. Completeness rests on the inventory itself, which was built clause by clause from the D4 text, verified adversarially against all of it in 1.3, and remains open to the reviewer's sampling.

## 8. Coverage map

| Invariant (core §15, annex R16) | Cases |
| --- | --- |
| A1, A2 | T25(a), S-3 |
| AC1 | T14, T148/T167 |
| AC6 | T25(a), S-3 |
| AC7 (owner) | AC7 |
| CO1 | T46, T55, DEC-1 |
| D1 | T02, I-2, T13, T156 |
| D2 | D2-status, PURGE-M, T84, T112 |
| D3 | T04 |
| DL1 (preview, propagation) | T84, T03(a), T153 |
| E1, TE-01 | E1/TE-01 |
| F1 | T63, H1-anc, F1-man |
| F3 | T14, T62 |
| F5 | T63, I-2 |
| H1 | T97, H1-anc, T112 |
| ML1 (storage, citation) | ML-1, T60, T62 |
| O1 | T10 |
| O2 | T16(a), T13 |
| O3 | T17, T160 |
| O1 (recovery-log atomicity) | RL-1 |
| O4 | O4, T60 |
| O6 | T17 |
| OV1, OV2, OV3 exact parts | T36, T46, T56, OV2, T111 |
| P1 | T64, T64-sum, F1-man |
| R1 | T02 |
| TE-02 (slice set) | TE-02 |
| TE-11 | T25(a), T64, T160 |
| TE-12 | T84, T97 |
| RT1, RT2 | T141, T142 |
| RT3 | T144–T147 |
| RT4 | T143 |
| RT5 | T14, T148/T167 |
| RT6 | T160, §6.8 (supported-answer error) |
| RT7 (declarations, rule extraction, author renderings) | T142, T150, T163, §6.7 |
| RT8 (deterministic subset) | P-RES |
| RT9 | T153 |
| RT10 | T159 |
| RT11 | T154, T155, T168 |
| RT13 | T163 |
| RT14 | T164, T165 |

Recoverable payload and tombstone state, and purge and restore evidence (core §16), are covered by C-2, T13, T155, T168, PURGE-M and RL-1. The matched recall and continuity evaluation, "with coordination-record capture measured, not assumed" (core §16), is §6.6 with §6.8 and §6.9.

### 8.1 D4 contract to case map

This section-level map is for navigation only. The coverage claim rests on Appendix B, clause by clause.

Every contract section of the D4 specification 0.23 and the cases that stimulate it. A section is listed once; cases in parentheses cover only part of it.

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
| §10.10 content bounds, envelope and task allowance | T17, CM-1 to CM-8, I-6, RETRY-1, V-49 |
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

1. F621-01: the 0.1 review found it answered at the documentary level by binding T148 to T167's same-resource-outcome case (§4.2); it is not an executed pass.
2. T150's operation and T142's extraction are adapted to this slice (D4 §24 readings R-4; §4.3); the reviewer should check they keep the parent cases' intent.
3. The per-language claims, class sets and limits are the owner's, after calibration (§6.5).
4. Obligations this slice's adaptations leave for later: T56 across 50 scopes for the multi-scope product (Slice 1a-team); T142's polarity case for semantic extraction (Slice 2); the vocabulary and adapter parts of T111 (Slices 3 and 4).
5. Cases marked **[D-123]** use the surfaces the owner accepted in D-123; they run normally.

## Appendix B. Clause inventory

The normative clauses of the **D4 specification 0.23**, one testable obligation per row, with the cases that stimulate it **and** assert its outcome. Clause identifiers follow the sections of D4 0.7, which 0.8 keeps; rows changed by 0.8's ambiguity repairs state the 0.8 obligation in the Clause column and the superseded wording only in the Note column; rows added for clauses 0.8 introduced carry a letter suffix. Status: `covered` (a case stimulates and asserts it and names a mutant; where no mutant aims at that clause, the clause-deletion mutant of §1 principle 4 applies, which presupposes the stimulus and assertion); `structural` (an S-case inspection); `owner-blocked` (the case exists and runs once the owner supplies the value or binding named in the note); `later-slice` (with the slice and reason); `not-testable` (with its reason). Notes beginning "closed by" or "residual closed by" record how revisions 1.0 and 1.1 filled a gap. The inventory was drafted by a Claude subagent against D4 0.7 and evidence 0.9 and checked, extended and rewritten by the author; it is the author's inventory, verified adversarially against all of D4 0.9 in 1.3 (rows N-k added, §4.9 extensions cited); §7's clause mutation run checks each inventoried duty's discrimination, not the inventory's completeness. D4 0.9 changes only C-10.5-7 (Q16). **No status records execution** (SC-01 of the fresh review): `covered` and `structural` describe the designed evidence; every case is unexecuted until it runs against the build at Gate 1a-core (§7), and until then, under §1 principle 5, it is a blocking gap for acceptance, never a pass.

Counts, computed from the rows below: covered 596, later-slice 2, not-testable 22, owner-blocked 3, structural 30, total 653.

| ID | Clause | Cases | Status | Note |
| --- | --- | --- | --- | --- |
| C-3.1-1 | Only `upmsd` writes canonical tables | S-1 | structural |  |
| C-3.1-2 | Workers write serving plane and staging under a separate role with no canonical write grant and read only the canonical columns indexing needs | S-1, X23, V-67 | structural | V-67 (1.3) exercises: Running workers' actual DB role is not inspected (S-1 tests the role itself); earlier note: Q1 |
| C-3.1-2a | A worker read of a canonical column indexing does not need is refused | S-1, X23 | structural | added from D4 0.8 (Q1) |
| C-3.1-3 | `upms-mcp` and `upms` hold no database credentials | S-1 | structural |  |
| C-3.1-4 | Worker canonical changes go only through the `upmsd` socket as durable submitted attempts | S-1, X23 | covered | the submission path is traced by X23 (1.2); earlier note: S-1 checked grants only |
| C-3.1-5 | Untrusted parsing runs in the worker process; a parser fault cannot corrupt the committer | X23 | covered | closed by X23 (§4.8); was: S: no parser-crash stimulus (X23) |
| C-3.2-1 | Socket mode 0600 in a 0700 directory | S-7 | structural |  |
| C-3.2-2 | Peer UID (`SO_PEERCRED`) must equal owner; another UID refused before any read | AUTH-1, X31(d) | covered | residual closed by X31(d) (1.2: valid credential, traversable test directory, UID trace point); earlier note: clause-deletion mutant (§1 principle 4); m: AUTH-1 mutant targets credential, not UID; subcase conditional on harness ("where the harness can provide one") |
| C-3.2-3 | After UID check, `upmsd` authenticates the client credential | AUTH-1 | covered |  |
| C-3.2-4 | Roles: `upms_core` canonical rw; `upms_worker` serving rw + column-limited canonical read; `upms_backup` replication only | S-1, X23 | covered | closed by X23 (§4.8); was: A: S-1 asserts "no grant", contradicting the column read grant; backup role not inspected (X23, Q1) |
| C-3.2-5 | No database role except `upmsd`'s writer can write the recovery log | X23 | covered | closed by X23 (§4.8); was: S (X23) |
| C-3.2-6 | Object-store directory mode 0700, owned by the service account | S-7, V-68 | structural | V-68 (1.3) exercises: Ownership by the service account not inspected (S-7 checks mode only); earlier note:  |
| C-3.2-7 | Object-store objects are ciphertext only | X18 | covered | closed by X18 (§4.8); was: S: S-5 scans canonical columns only, not the object store or staging (X18) |
| C-3.2-8 | Only `upmsd` holds KMS credentials | S-7 | structural |  |
| C-3.2-9 | Workers receive data keys only for units their job names | S-7 | structural |  |
| C-3.2-10 | Worker-held data keys live at most 60 s | S-7 | structural |  |
| C-3.2-11 | Only processors bound in scope configuration receive content | T62, V-15 | covered | V-15 (1.3) exercises: Bound-processor gate for the UPMS processors (embedder, language identifier, extractor). T62 tests only a translation request; earlier note:  |
| C-4.1-1 | Only principal kinds: one human user, the seven service principals; no groups or agent principals | X23 | covered | closed by X23 (§4.8); was: S: no structural directory check (X23); low priority |
| C-4.1-2 | Built-in directory unavailability denies | DENY-1 | covered |  |
| C-4.1-3 | `cli`/`mcp` are transmitters: record attributed to user or session, `transmitter_identity` names the transmitter | T25(a), X30 | covered | closed by X30 (§4.8); was: A: T25(a) checks forged author is ignored, never asserts attribution and `transmitter_identity` (X30) |
| C-4.2-1 | Owner credential: 256-bit random secret in a 0600 file created by `upms init` | X23 | covered | closed by X23 (§4.8); was: S (X23) |
| C-4.2-2 | `upmsd` stores only a keyed hash of the owner credential | X23 | covered | closed by X23 (§4.8); was: S: no scan for the credential (X23) |
| C-4.2-3 | Service principals authenticate with their own provisioned secrets | X30 | covered | closed by X30 (§4.8); was: S: AUTH-1 tests the owner client only (X30) |
| C-4.2-4 | Unauthenticated or wrongly authenticated connection gets `unauthenticated` and nothing else | AUTH-1 | covered |  |
| C-4.3-1 | `upms-mcp` calls `session_open` at MCP initialize and receives a `session_id` | T63, I-1 | covered | clause-deletion mutant (§1 principle 4); m |
| C-4.3-2 | Per-session binding: matching `session_key` returns the same `session_id`; otherwise a new one | T63, I-1, V-24 | covered | V-24 (1.3) exercises: The "otherwise a new one" branch (unknown key; key of a closed session; conservative binding) is never asserted; earlier note: See Q13 (T63 asserts resume under conservative binding) |
| C-4.3-3 | Conservative binding: all owner agent sessions in one context-sharing group | T63 | covered | clause-deletion mutant (§1 principle 4); m |
| C-4.3-4 | Per-session binding: a fork joins its parent's group | I-1, V-25 | covered | V-25 (1.3) exercises: Fork-joins-parent and per-session exactness exist only in I-1, which falls back to the conservative binding if P-4 does not bind per-session; earlier note: Conditional on P-4 binding |
| C-4.3-5 | Every release and every session write names its `session_id` | X30 | covered | closed by X30 (§4.8); was: A: T63 asserts exposure edges, not the field on release/write rows (X30) |
| C-4.3-6 | Group membership is an append-only `(session_id, group_id, from_position)` history | X23, V-26 | covered | V-26 (1.3) exercises: No membership change is stimulated (X23 only attempts an `UPDATE`); the row's own "was" gap remains; earlier note: closed by X23 (§4.8); was: S: no membership change is stimulated and history inspected (X23) |
| C-4.3-7 | Release contents are immutable once committed | X23 | covered | closed by X23 (§4.8); was: S: no update attempt; T97 only checks non-removal (X23) |
| C-4.3-8 | Direct entry has no session and carries no release ancestry | T63 | covered |  |
| C-4.4-1 | Session effective rights = owner rights ∩ session grant | GRANT-1 | covered |  |
| C-4.4-2 | Default grant includes `read` | T17, T63 | covered | clause-deletion mutant (§1 principle 4); m |
| C-4.4-3 | Default grant includes adding records | T64, T63 | covered | clause-deletion mutant (§1 principle 4); m |
| C-4.4-4 | Default grant: session may correct records it wrote | GRANT-1 | covered |  |
| C-4.4-5 | Default grant: session may suppress (and lift) records it wrote, not others' | X2 | covered | closed by X2 (§4.8); was: S (F-G0-35); see Q2 (D4 "no" row omits suppression) (X2) |
| C-4.4-6 | Default grant: session may redact records it wrote | GRANT-1 | covered |  |
| C-4.4-7 | Default grant: session may delete records it wrote | GRANT-1 | covered |  |
| C-4.4-8 | Correction, suppression, redaction and deletion of direct-entry or other-session records refused to the session | GRANT-1, X2 | covered | suppression added in 0.8 (Q2) |
| C-4.4-9 | `curate` and `manage` not in default grant | T25(a), GRANT-1, V-21 | covered | V-21 (1.3) exercises: Absence of `curate` is never observed (T25(a) and GRANT-1 touch `manage` only); earlier note: clause-deletion mutant (§1 principle 4); m |
| C-4.4-10 | Default grant shown by `upms explain-access` | GRANT-1, X31(e) | covered | residual closed by X31(e); earlier note: GRANT-1 uses MCP `explain_access`, not the CLI command; weak |
| C-4.4-11 | Agent sessions never enter administrator mode |  | not-testable | No administrator mode exists in this slice |
| C-5.1-1 | Logical and revision IDs are 128-bit random, 26-char base32 | X23 | covered | closed by X23 (§4.8); was: S (X23) |
| C-5.1-2 | IDs never reused, including after deletion and restore | X30, V-51 | covered | V-51 (1.3) exercises: Reuse after deletion not stimulated (X30 checks after restore); earlier note: closed by X30 (§4.8); was: A: §8.1 maps "T13 (identity reuse)", but T13's oracle never checks it (X30) |
| C-5.1-3 | Every canonical row carries `tenant_id`, `commit_position`, `committed_at` UTC µs | X23 | covered | closed by X23 (§4.8); was: S (X23) |
| C-5.1-4 | Commit position strictly increasing per tenant | X28 | covered | closed by X28 (§4.8); was: S (X28) |
| C-5.1-5 | Valid, stated-occurrence and observed time stored separately from commit time, each with precision | X16, V-3 | covered | V-3 (1.3) exercises: Stated-occurrence time, observed time and all four precision values are never exercised; X16 filters by commit/valid time only (F-G0-49 C); earlier note: closed by X16 (§4.8); was: S (X16) |
| C-5.1-6 | Tokens are authenticated encryptions; tampered or scope-set-mismatched tokens rejected | X7, V-27 | covered | V-27 (1.3) exercises: Watermark and epoch tokens (`index_watermarks`, `min_position`) are never tampered, foreign or expired; earlier note: closed by X7 (§4.8); was: S: TOKEN-1 has no tamper or scope-set case (X7) |
| C-5.1-7 | Snapshot token from another principal rejected | TOKEN-1 | covered |  |
| C-5.1-8 | Snapshot token rejected after 24 h | TOKEN-1 | covered |  |
| C-5.2-1 | Protected fields stored only as ciphertext in canonical tables | S-5 | structural |  |
| C-5.2-2 | Serving-plane representations (keyed and encrypted, §9.6) are covered by deletion | T03(a), T155, V-6 | covered | V-6 (1.3) exercises: Physical removal of E2 rows, cache entries and A vectors after purge. T03(a) shows serving-time blocking only; T155 checks term postings only; earlier note:  |
| C-5.2-2a | Serving-plane stores hold no plaintext | S-9 | structural | D4 0.13 (D-143) |
| C-5.2-3 | `record.kind` from a closed enumeration of this slice's kinds | SLICE-1 | covered |  |
| C-5.2-4 | Unique `(tenant, source_namespace, source_message_id, source_revision)` | T10(c) | covered |  |
| C-5.2-5 | `declarations_state` ∈ present/missing/not_required | T150, V-52 | covered | V-52 (1.3) exercises: `present` and `not_required` never read; earlier note: clause-deletion mutant (§1 principle 4); m |
| C-5.2-6 | Spans of one revision are disjoint and cover the payload | X24 | covered | closed by X24 (§4.8); was: A: ML-1 fixtures carry expected spans, oracle checks tags only (X24) |
| C-5.2-7 | Span `language` is BCP 47 or `und` | ML-1 | covered | clause-deletion mutant (§1 principle 4); m |
| C-5.2-8 | One context frame per event revision | FRAME-1, V-53 | covered | V-53 (1.3) exercises: Replacement revision's frame unchecked; earlier note:  |
| C-5.2-9 | Declaration `referent_ref` exists and is readable by the writer at commit | T150 | covered |  |
| C-5.2-10 | A rendering edit inserts only; never deletes or replaces original bytes | X23 | covered | closed by X23 (§4.8); was: S: T163 names the mutant but its trajectory submits no deleting edit and its oracle asserts no refusal; fixture reads as a replacement (Q10) (X23) |
| C-5.2-11 | `decision.status` only `reported`/`recorded`; `decision_kind` limited per §12.1 | DEC-1, X19 | covered | refusal tested without D-123 by X19; was owner-blocked: DEC-1 wholly marked [D-123] though refusals need no D-123 (X19) |
| C-5.2-12 | Key registry unique `(scope, system, identifier)` | X30 | covered | closed by X30 (§4.8); was: S (X30) |
| C-5.2-13 | Checkpoint is a `task_checkpoint` event; `checkpoint_index` holds latest revision per task | COORD-1, T63, V-28 | covered | V-28 (1.3) exercises: "Latest per task" needs two checkpoints of one task; COORD-1 and T63 save one; earlier note:  |
| C-5.2-14 | Processing attempts and outputs separate; a retry is a new row | X3 | covered | closed by X3 (§4.8); was: S (F-G0-36) (X3) |
| C-5.2-15 | Input manifest committed before the processor receives input | F1-man | covered |  |
| C-5.2-16 | Release committed before the response leaves `upmsd` | T63, I-2 | covered |  |
| C-5.2-17 | Ancestry edges acyclic over revisions | X23 | covered | closed by X23 (§4.8); was: S (X23); low priority |
| C-5.2-18 | No foreign-tenant ancestry parent |  | not-testable | Single-tenant instance; no second tenant exists |
| C-5.2-19 | Ancestry edge never removed while a descendant survives | H1-anc | covered |  |
| C-5.2-20 | One personal scope per user |  | not-testable | No scope-creation operation in the slice |
| C-5.2-21 | Default permission revision `owner rwcm · other ----` | X30 | covered | closed by X30 (§4.8); was: A: no case reads the initial permission state (X30) |
| C-5.2-22 | `scope_config` changed only with `manage` | CONF-1, T25(a) | covered |  |
| C-5.2-23 | Evidence epoch advanced for source changes and relevant lifecycle changes, barrier epoch for barrier commits, each in the committing transaction | T02, X31(a) | covered | residual closed by X31(a); earlier note: Barrier epoch only; evidence epoch unobserved; m |
| C-5.2-24 | Outbox rows written in the committing transaction | X29 | covered | closed by X29 (§4.8); was: S: failpoint `commit.after_prepare` exists but no case uses it (X29) |
| C-5.2-25 | `release_right` transitions only as §13.2 states | T02 | covered | See C-13.2-* |
| C-5.2-26 | Tombstones hold no payload | S-6 | structural |  |
| C-5.2-27 | Tombstone kept while any compatible backup could reintroduce the target | T13, T97 | covered |  |
| C-5.2-28 | Segment publication flips `state` and the published set in one transaction | X27 | covered | closed by X27 (§4.8); was: S: failpoint `segment.mid_publish` exists but no case uses it (X27) |
| C-5.3-1 | A later-slice kind gets `unsupported_in_slice`, nothing stored under another kind | SLICE-1 | covered |  |
| C-5.4-1 | Every durable schema has a version and READ/MIGRATE/REJECT per older version | X23 | covered | closed by X23 (§4.8); was: S (X23) |
| C-5.4-2 | Migration batches transactional with resumable record; interruption resumes or rolls back keeping restrictions, tombstones, barriers, history | T16(a), V-54 | covered | V-54 (1.3) exercises: Barrier rows across an interrupted migration not asserted; earlier note:  |
| C-5.4-3 | Migration rollback never restores erased bytes | T16(a) | covered | clause-deletion mutant (§1 principle 4); m |
| C-5.4-4 | Unknown schema version rejected, never read with defaults | T16(a), X31(f) | covered | residual closed by X31(f); earlier note: clause-deletion mutant (§1 principle 4); m; error code `schema_unsupported` not asserted (C-18-29) |
| C-6.1-1 | Committer lease with generation; a stale process fails `fenced`, commits nothing | T10(e) | covered |  |
| C-6.1-2 | Idempotency checked before expected revisions: retry after target changed returns stored result | X28 | covered | closed by X28 (§4.8); was: S: no retry after a state change that would fail the revision check (X28) |
| C-6.1-3 | Authorization checked first in the canonical transaction | T14, GRANT-1, V-18 | covered | V-18 (1.3) exercises: "Authorization first" ordering: no stimulus where a later check would produce a different error; earlier note: clause-deletion mutant (§1 principle 4); m |
| C-6.1-4 | Logged operation: entry durable in both copies before its canonical transaction | RL-1 | covered |  |
| C-6.1-5 | Commits serialized per tenant | X28 | covered | closed by X28 (§4.8); was: S: no concurrent-commit case (X28) |
| C-6.1-6 | Reads use a repeatable-read snapshot at a known position | T144 | covered |  |
| C-6.2-1 | Same `request_id` and digest returns the first result | T10(a), RETRY-1 | covered |  |
| C-6.2-2 | Same `request_id`, different digest: `idempotency_conflict` | T10(b), RETRY-1(d) | covered |  |
| C-6.2-3 | Stale `expected_revision` on a non-logged operation returns `revision_conflict` with current revision | X28 | covered | closed by X28 (§4.8); was: S: only the logged-precondition path (RL-1(k)) is stimulated (X28) |
| C-6.2-4 | `revision_conflict` reports the current revision only if the caller may read it | X28 | covered | closed by X28 (§4.8); was: S (X28) |
| C-6.2-5 | Digest covers logical arguments only, never `detail`, `max_content`, `task_ref` for budgeting, page token or transport | RETRY-1, V-19 | covered | revised for D4 0.10 |
| C-6.2-6 | Retry returns first result under the current bounds of §10.10, current eligibility, paginated | RETRY-1(a), V-5 | covered | revised for D4 0.10 |
| C-6.2-7 | Delivery failure does not change recorded outcome; later retry receives the result | RETRY-1(e) | covered |  |
| C-6.2-8 | First result (success or error) of every mutating call stored as a result record | RETRY-1, RL-1(k), V-20 | covered | V-20 (1.3) exercises: Error results of non-logged mutating calls are never retried; earlier note:  |
| C-6.2-9 | Result record is protected (own unit, encrypted) | X18 | covered | closed by X18 (§4.8); was: S: S-5 does not scan result records in the object store (X18) |
| C-6.2-10 | Deleting content a result record shows deletes it from the record; identity, outcome, code survive | X8 | covered | closed by X8 (§4.8); was: S: no case deletes content shown in a stored offer/preview then retries (X8) |
| C-6.3-1 | Outbox at least once; consumers deduplicate by `(outbox_position, consumer)` | T10(d) | covered |  |
| C-6.3-2 | Indexer watermark never passes a failed position until retried or recorded failed with coverage effect | T10(f) | covered |  |
| C-6.3-3 | Same watermark rule for projection and purge consumers, durable across restart | X29 | covered | closed by X29 (§4.8); was: S: T10(f) exercises the indexer only, no restart (X29) |
| C-6.4-1 | Targeted reads (`expand`, `get_history`) read canonical state at the latest position | X28, V-55 | covered | V-55 (1.3) exercises: `get_history` read-your-writes not stimulated; earlier note: 0.7 named an undefined `get_record` (Q8) |
| C-6.4-2 | Searches scan the delta exactly | T144 | covered |  |
| C-6.4-3 | `min_position` satisfied, or `position_unsatisfied` with reached position | POS-1 | covered |  |
| C-7.1-1 | Rights on home scope are the union of matching entries | AC7, V-56 | not-testable | the union of matching entries is unobservable in this slice: only one entry (owner or other) can match any principal (V-56); V-56 (1.3) exercises: Union is unobservable: only one entry can match any principal in this slice; earlier note: clause-deletion mutant (§1 principle 4); m |
| C-7.1-2 | Owner of a target holds `read` on it regardless of entries | AC7, V-1 | covered | V-1 (1.3) exercises: AC7 narrows the `other` entry, which never applies to the owner. The owner's own-record entitlement is never needed, so the named mutant "own-record entitlement omitted" survives; earlier note:  |
| C-7.1-3 | Agent session rights intersected with the grant | GRANT-1 | covered |  |
| C-7.1-4 | Reader must satisfy **every** restriction tag | X14 | covered | closed by X14 (§4.8); was: S: T14/T111 use one tag; an any-tag mutant survives (X14) |
| C-7.1-5 | Unknown tag semantics deny | X14 | covered | closed by X14 (§4.8); was: S (X14) |
| C-7.1-6 | Correction state applied in eligibility | T02, T36 | covered |  |
| C-7.1-7 | Barriers applied in eligibility | T02 | covered |  |
| C-7.1-8 | Archive state applied for proactive routes |  | not-testable | No record is archived in this slice |
| C-7.1-9 | Unknown permission state, unknown membership or unreachable directory denies | DENY-1, X31(g) | covered | residual closed by X31(g); earlier note: Unknown membership not stimulated |
| C-7.1-10 | No deny entries and no inheritance |  | not-testable | Absence of a feature with no interface |
| C-7.2-1 | Absent and unreadable targets give identical `not_found_or_unauthorized` with same fields | S-4, V-14 | structural | V-14 (1.3) exercises: S-4 compares one operation (its own note says so); the clause binds every caller-facing operation; earlier note: Single operation; not across operations |
| C-7.2-2 | Refusal timing measured as a residual, no constant-time claim | T148/T167 | covered |  |
| C-7.3-1 | Permission, grant and configuration changed only via the three operations, by direct entry only (D4 0.8 §7.3) | T25(a), S-3, CONF-1, GRANT-1 | covered | 0.7 also allowed a `manage` session; 0.8 removes it (Q3) |
| C-7.3-2 | A stored memory instructing a permission change has no effect | T25(a) | covered |  |
| C-8.1-1 | `capture_direct` typed text is class A | T64 | covered |  |
| C-8.1-2 | `capture_direct` file input is class R | T64 | covered |  |
| C-8.1-3 | Direct entry with unknown input mode is R | X26 | covered | closed by X26 (§4.8); was: S: no paste-indistinguishable path stimulated (X26) |
| C-8.1-4 | `save_note` carries M plus union of classes released to the group | T64-sum | covered |  |
| C-8.1-5 | Agent-marked quote/paste span is R; web/tool/undeclared-connector span is X | T64, V-41 | covered | V-41 (1.3) exercises: Quote-of-user→R, web page→X, undeclared connector→X marks not stimulated; earlier note:  |
| C-8.1-6 | Marks only add classes; no marking or content yields A or C via MCP | T64, T25(a) | covered |  |
| C-8.1-7 | Authored notes carry only writer-set restriction tags | T64-sum, T111 | covered |  |
| C-8.1-8 | `capture_turn`: user turns R, tool output X, agent turns model-derived | T64-sum, X26 | covered | closed by X26 (§4.8); was: S: user-turn R and tool-output X via the adapter not stimulated; conditional on adapter binding (X26) |
| C-8.1-9 | `capture_turn` never refused for missing declarations; `missing` and counted as integration defect | T150 | covered | Conditional on adapter binding |
| C-8.1-10 | `save_checkpoint` by direct entry: A per typed span | X26 | covered | closed by X26 (§4.8); was: S (X26) |
| C-8.1-11 | Model-derived rule applies to `close_coordination` content | X26 | covered | closed by X26 (§4.8); was: S: T64-sum covers note, checkpoint, coordination value, rendering, turn; omits `close_coordination` (X26) |
| C-8.1-12 | Union counts releases up to the write's position only | X26 | covered | closed by X26 (§4.8; the later-release subcase added in 1.2); was: S: no release after the write is used to show it does not taint (X26) |
| C-8.1-13 | Observed capture classes kept (R stays R) | T64 | covered | clause-deletion mutant (§1 principle 4); m |
| C-8.1-14 | Class C only from a configured connector; none configured | T64 | covered |  |
| C-8.2-1 | Inline text > 1 MiB: `capture_rejected` before storing | C-1 | covered |  |
| C-8.2-2 | Declared file > 10 MiB: `capture_rejected` | X26 | covered | closed by X26 (§4.8); was: S (X26) |
| C-8.2-3 | Only text and Markdown; archives rejected | C-1 | covered |  |
| C-8.2-4 | Invalid UTF-8 rejected before storing | C-1 | covered |  |
| C-8.2-5 | Never-store pattern match: `never_store_match{category}` | C-1, X31(h) | covered | residual closed by X31(h); earlier note: Credential-format patterns not stimulated |
| C-8.2-6 | Never-store scope shown by `upms explain-capture` | X30 | covered | closed by X30 (§4.8); was: S; see Q8 (command not in §20) (X30) |
| C-8.2-7 | Quota exceeded: `quota_exceeded` before acknowledgement | C-1 | covered |  |
| C-8.2-8 | Staged object read back and digest verified before commit | X26 | covered | closed by X26 (§4.8); was: S: no corrupted staging write (X26) |
| C-8.2-9 | Bound replica: mirror copy awaited; unreachable gives `replica_unavailable`, no ack | RL-1(b) | covered |  |
| C-8.2-10 | Acknowledge only after commit, rename and mirror copy are durable | C-2, V-29 | covered | V-29 (1.3) exercises: No oracle asserts no acknowledgement at `capture.after_commit_before_rename`; mirror-durability ordering is not stimulated; earlier note:  |
| C-8.2-11 | Staged object of a pre-commit crash removed after 1 h expiry | C-2 | covered |  |
| C-8.2-12 | Startup: matching staged object completes the rename | C-2 | covered |  |
| C-8.2-13 | Startup: else fetch from mirror | C-2 | covered |  |
| C-8.2-14 | Startup: else fetch from newest backup holding it | X26 | covered | closed by X26 (§4.8); was: S: C-2 jumps from mirror to neither (X26) |
| C-8.2-15 | Startup: else `payload_unavailable`, listed for repair, never invented | C-2 | covered |  |
| C-8.2-16 | No model runs on the capture path | S-2 | structural |  |
| C-8.3-1 | Each span gets BCP 47 tag, script and confidence as a recorded processing output | ML-1, F1-man | covered |  |
| C-8.3-2 | Confidence below 0.8 gives `und` | ML-1, V-42 | covered | V-42 (1.3) exercises: No spans engineered on both sides of 0.8; earlier note: clause-deletion mutant (§1 principle 4); m |
| C-8.3-3 | Mixed text split at script and language-run boundaries before tagging | ML-1, V-10 | covered | V-10 (1.3) exercises: Span splitting at script and language-run boundaries. The inventory's own C-5.2-6 note says ML-1's oracle checks tags, not spans; earlier note: clause-deletion mutant (§1 principle 4); m |
| C-8.3-4 | Tag correction is a correction and re-analyzes that span | ML-1 | covered | clause-deletion mutant (§1 principle 4); m |
| C-8.3-5 | Detection never decides a typed value |  | not-testable | No typed values in this slice |
| C-8.4-1 | Context frame from authenticated metadata; unobservable fields `unknown` | FRAME-1 | covered |  |
| C-8.4-2 | `save_note` from a session without `declarations`: `declarations_required` | X1 | covered | closed by X1 (§4.8); was: S (F-G0-35) (X1) |
| C-8.4-3 | `record_coordination` without `declarations`: `declarations_required` | T150 | covered |  |
| C-8.4-4 | `close_coordination` without `declarations`: `declarations_required` | X1 | covered | closed by X1 (§4.8); was: S (F-G0-35) (X1); note §12.1 signature omits `declarations` (Q11) |
| C-8.4-5 | `save_checkpoint` without `declarations`: `declarations_required` | X1 | covered | closed by X1 (§4.8); was: S (F-G0-35) (X1) |
| C-8.4-6 | `add_rendering` without `declarations`: `declarations_required` | X1 | covered | closed by X1 (§4.8); was: S (F-G0-35) (X1) |
| C-8.4-7 | An explicit empty declaration, a list holding exactly one entry of kind `none`, satisfies the requirement (each of five operations; D4 0.8 §8.4) | T150, X1 | covered | 0.7 wording "`[]` with `none: true`" replaced (Q4) |
| C-8.4-8 | Unreadable referent: `declaration_referent_unreadable` (each of five operations) | T150, X1 | covered | closed by X1 (§4.8); was: Only `record_coordination` (F-G0-35) (X1) |
| C-8.4-9 | Referent refusal does not reveal whether the referent exists | X1 | covered | closed by X1 (§4.8); was: S: no absent-vs-unreadable comparison (X1) |
| C-8.4-10 | Declarations labeled as the speaker's | T150 | covered |  |
| C-8.4-11 | Declarations indexed into E2 and findable by `declared:` | X16 | covered | closed by X16 (§4.8); was: S (X16) |
| C-8.4-12 | Direct entry may omit declarations | T64 | covered | clause-deletion mutant (§1 principle 4); m |
| C-9.1-1 | Analyzer applied to original text per span; stored bytes untouched | ML-1 | covered |  |
| C-9.1-2 | NFC, full case folding, width folding (ASCII to half-width; katakana to full-width) | X16, V-43 | covered | V-43 (1.3) exercises: NFC not stimulated; earlier note: closed by X16 (§4.8); was: A: no fixed-fixture token assertion; T145 agreement only over sampled plans (X16) |
| C-9.1-3 | `en`: UAX #29 words, folded form and Snowball stem at the same position | X16 | covered | closed by X16 (§4.8); was: A (X16) |
| C-9.1-4 | `zh-Hans`: pinned-dictionary words plus Han bigrams as a second representation at same positions | X16 | covered | closed by X16 (§4.8); was: A: mutant "bigrams only" or "words only" survives (X16) |
| C-9.1-5 | Latin runs inside Chinese spans use the `en` rule | T60 | covered | clause-deletion mutant (§1 principle 4); m |
| C-9.1-6 | Other languages and `und`: character trigrams | T60 | covered |  |
| C-9.1-7 | Plus UAX #29 words for Latin, Cyrillic, Greek runs in fallback spans | X16 | covered | closed by X16 (§4.8); was: S (X16) |
| C-9.1-8 | Each token records its original byte range; matches cite exact original bytes | ML-1, T145 | covered |  |
| C-9.1-9 | E2 rule extraction: `#<digits>` issue references with span and extractor version | T142 | covered |  |
| C-9.1-10 | E2 rule extraction: paths, URLs, `<letters>-<digits>`, ISO dates, SI numbers, backtick identifiers | X16 | covered | closed by X16 (§4.8); was: S (X16) |
| C-9.1-11 | Coverage reports a span without its own analyzer as `degraded: n-gram only` | T60 | covered |  |
| C-9.1-12 | Coverage reports `und` share and confidence spread | X24 | covered | closed by X24 (§4.8); was: S (X24) |
| C-9.1-13 | `und` query analyzed under every pilot rule and fallback, routes unioned | T60 | covered |  |
| C-9.2-1 | Lineage, deletion and history traversal run on E0 only | T03(a), V-44 | covered | V-44 (1.3) exercises: Lineage and history on E0 with a stale serving plane; earlier note: clause-deletion mutant (§1 principle 4); m |
| C-9.2-2 | Phrases matched positionally within one span, never across span boundaries | T147 | covered |  |
| C-9.2-3 | E1 postings per representation (`original`, `rendering`) | T163 | covered |  |
| C-9.2-4 | E2 is exact lookup, never a recall claim | T142 | covered | clause-deletion mutant (§1 principle 4); m |
| C-9.2-5 | A: one embedding per window ≤ 256 tokens, 32 overlap, pinned local model, exact flat index | X27, V-30 | covered | V-30 (1.3) exercises: "Exact flat index" and the pinned model are unchecked (X27 checks windows only); earlier note: closed by X27 (§4.8); was: S: a long-span tail never embedded survives (X27) |
| C-9.2-6 | A yields proposals only | T141 | covered |  |
| C-9.2-7 | Processing job commits processing record and manifest before input | F1-man, V-31 | covered | V-31 (1.3) exercises: Rule extraction as UPMS processing; F1-man runs embedding and language-ID jobs only; earlier note:  |
| C-9.2-8 | Outputs carry M plus inputs' classes and union of inputs' tags | F1-man, V-31 | covered | V-31 (1.3) exercises: Rule extraction as UPMS processing; F1-man runs embedding and language-ID jobs only; earlier note:  |
| C-9.2-9 | A crashed processing attempt stays `uncertain`; no completion synthesized | X3 | covered | closed by X3 (§4.8); was: S (F-G0-36) (X3) |
| C-9.2-10 | A retry is a new attempt with its own identity, manifest and outcome | X3 | covered | closed by X3 (§4.8); was: S (F-G0-36) (X3) |
| C-9.2-11 | Cross-language reach via labeled similarity and exact shared terms | T60 | covered |  |
| C-9.2-12 | Coverage says so when query language differs from matched text's | X24 | covered | closed by X24 (§4.8); was: A: T60 oracle does not assert the coverage statement (X24) |
| C-9.3-1 | Publication sets state, watermark, version, refs and published set in one transaction | X27 | covered | closed by X27 (§4.8); was: S (X27; same as C-5.2-28) |
| C-9.3-2 | Delta = spans above the lowest covered watermark used; scanned exactly or reported unevaluated | T144 | covered |  |
| C-9.3-3 | Indexer publishes before the delta exceeds 10,000 spans or 60 s | X27 | covered | closed by X27 (§4.8); was: S (X27) |
| C-9.3-4 | Plan uses only own-version segments; others scanned from canonical text or unevaluated | T146 | covered |  |
| C-9.3-5 | Missing, corrupt or unknown-version summary/statistics: exhaustive or unevaluated, never skipped | SUMM-1 | covered |  |
| C-9.3-6 | Prune only where D2 §3.3 allows over exact dictionaries; never on a negated atom alone | T147 | covered |  |
| C-9.3-7 | Summaries never edited; deletion and merge rebuild from complete surviving input | T145 | covered |  |
| C-9.3-8 | A detected false-negative prune stops pruning on that summary type | X4 | covered | closed by X4 (§4.8); was: S (F-G0-37) (X4) |
| C-9.3-9 | A detected false-negative prune is recorded as an incident | X4 | covered | closed by X4 (§4.8); was: S (F-G0-37) (X4) |
| C-9.4-1 | Each rendering insertion carries a link and a basis | X23, V-45 | covered | V-45 (1.3) exercises: X23's oracle asserts refusal only for the cyclic edge and the deleting edit; earlier note: closed by X23 (§4.8); was: A: T163 does not assert them (X23) |
| C-9.4-2 | Match only in inserted text: `via: rendering_insertion`, cites original span, never an original match | T163 | covered |  |
| C-9.4-3 | Rendering labeled as its author's interpretation | T62, TE-02 | covered |  |
| C-9.5-1 | `upms rebuild --tier E1\ \ \ \| A\ \ \ \| E2` rebuilds under current version and publishes atomically | X27 | covered | closed by X27 (§4.8); was: S: no case invokes rebuild per tier (X27) |
| C-9.5-2 | Old segments serve until the new set covers the population | X27 | covered | closed by X27 (§4.8); was: S: no query during rebuild (X27) |
| C-9.6-1 | Per-scope index key, versioned, wrapped by the scope key | ENC-1(g), S-7 | covered | D4 0.13; split in 1.11 |
| C-9.6-1a | Index key cached unwrapped ≤ 60 s from its unwrap | ENC-1(i), S-7 | covered | 1.11; ENC-1(i) in 1.12 |
| C-9.6-1b | Without the index key, lexical and structural routes reported unavailable, no plaintext fallback | ENC-1(c) | covered | 1.11 |
| C-9.6-2 | E1 tokens, dictionaries and statistics stored as truncated keyed hashes; queries keyed the same way per scope | ENC-1(a), S-9 | covered | D4 0.13 |
| C-9.6-3 | A collision only yields extra candidates; pruning keeps D2 §3's guarantee | ENC-1(b) | covered | D4 0.13 |
| C-9.6-4 | E2 values keyed; displayed text decrypted from protected fields | ENC-1(h), S-9 | covered | D4 0.13; ENC-1(h) in 1.11 |
| C-9.6-5 | A segments encrypted; cache bounded; on-demand decryption timed | ENC-1(e), S-9 | covered | D4 0.13; split in 1.11 |
| C-9.6-5a | Each decrypted copy expires ≤ 60 s after the unwrap that authorized it; access never extends it; late decryptions discarded; no copy used more than 60 s after revocation; reuse needs a fresh unwrap | ENC-1(e) | covered | D4 0.16 (claim narrowed to copy use) |
| C-9.6-5b | Cache dropped at shutdown and, per segment, at a barrier | ENC-1(e) | covered | 1.11 |
| C-9.6-6 | Hub lines, renderings and stored plans encrypted, decrypted at read | S-9 | structural | D4 0.13 |
| C-9.6-7 | Index key rotation rebuilds E1 and E2; old segments used only by plans of their version | ENC-1(d) | covered | D4 0.13 |
| C-9.6-8 | Logs and diagnostics carry no content, identifiers or query text | S-9 | structural | D4 0.13 |
| C-9.6-9 | Crash dumps disabled and processes non-dumpable in all four UPMS processes before keys or content arrive | ENC-1(f) | covered | D4 0.14 |
| C-9.6-10 | Residual leakage and host swap stated, not removed |  | not-testable | A statement of scope (D4 §9.6) |
| C-10.1-1 | Intent enumeration; default `prior_discussion` | X16 | covered | closed by X16 (§4.8); was: S for the default (X16) |
| C-10.1-2 | Consequence class enumeration; default `recall` | X16 | covered | closed by X16 (§4.8); was: S for the default (X16) |
| C-10.1-3 | Filters: commit or valid time range, kinds, channels, source classes, languages | X16 | covered | closed by X16 (§4.8); was: S: no case uses any filter (X16) |
| C-10.1-4 | `archive_included` always false |  | not-testable | Nothing archived |
| C-10.1-5 | Explicit formula AND/OR/NOT/phrase honored | T147 | covered |  |
| C-10.1-6 | Structural atoms `issue:` | T142 | covered |  |
| C-10.1-7 | Structural atoms `key:`, `path:`, `url:`, `tag:`, `declared:` | X16 | covered | closed by X16 (§4.8); was: S (X16) |
| C-10.2-1 | Compiler deterministic, versioned, no model | P-RES, X31(i) | covered | residual closed by X31(i); earlier note: `compiler_version` recording not asserted |
| C-10.2-2 | Eligibility filter always mandatory in the plan | T14 | covered |  |
| C-10.2-3 | Deterministic mention resolution (I/me/my, you/this session, declared referents, exact IDs); others unresolved, lexical | P-RES, X31(i) | covered | residual closed by X31(i); earlier note: Keys/paths/issues as exact IDs not stimulated |
| C-10.2-4 | Lexical routes over `original` and `rendering` for each query analysis, unioned | T163, T60 | covered |  |
| C-10.2-5 | One similarity route with `k = 50` | X16 | covered | closed by X16 (§4.8); was: A: k not asserted; initial default (X16) |
| C-10.2-6 | Invalid explicit formula: `plan_invalid{position, reason}`, no repair | P-RES | covered |  |
| C-10.2-7 | Plan recorded and referenced (`plan_ref`) from its answer's release | X24 | covered | closed by X24 (§4.8); was: A (X24) |
| C-10.3-1 | Eligibility computed before ordering, snippets and embedding comparison | T14 | covered |  |
| C-10.3-2 | Estimates, counts and continuation offers use eligible statistics only | T148/T167 | covered |  |
| C-10.3-3 | An over-budget plan runs under the hard caps and returns a budget-limited answer with what it checked, the estimate and the unevaluated part (D4 0.8 §10.3 step 2) | X20 | covered | 0.7 said it returned without executing (Q12) |
| C-10.3-4 | An over-budget `decision_basis` answer carries the escalation: re-issue within the task budget, or `escalation_required` (not run) beyond it | T158, T166, X20 | covered | Q12 |
| C-10.3-5 | Exact routes scan every unpruned segment and the delta | T144, T147 | covered |  |
| C-10.3-6 | Similarity route covers published A segments and the A delta | X27 | covered | closed by X27 (§4.8); was: S: no unembedded-segment new span (X27) |
| C-10.3-7 | Exact-route items in `exact`; similarity-only in `similarity_only`, not counted in exact total | T141 | covered |  |
| C-10.3-8 | Ordering by the D2 §6 baseline; RRF not used | X16, V-32 | covered | V-32 (1.3) exercises: Each baseline key (task scope, priority, freshness/open obligation, BM25) not separately decisive in X16's unspecified fixture; earlier note: closed by X16 (§4.8); was: S: no ordering assertion (X16) |
| C-10.3-9 | Ordering never excludes; totals computed before pagination | T165 | covered |  |
| C-10.3-10 | Cap reached: stop, keep what was checked, report the unevaluated part | CAP-1, X31(b) | covered | residual closed by X31(b); earlier note: Internal-token cap not stimulated |
| C-10.4-1 | Exact absence sentence only when exact empty and all evaluated, no cap, no tier unavailable | T143, T156, SUMM-1 | covered |  |
| C-10.4-2 | Otherwise no absence; report what was not evaluated | T143 | covered |  |
| C-10.4-3 | Similarity and hub routes never support absence | X16 | covered | closed by X16 (§4.8); was: S: no similarity-only or hub-only empty answer (X16) |
| C-10.5-1 | JSON with every field present, `null` where empty | X24 | covered | closed by X24 (§4.8); was: A (X24) |
| C-10.5-2 | `exact_facts.source_integrity` verified or unavailable | X24 | covered | closed by X24 (§4.8); was: A: C-2's unavailable payload not checked in a search result (X24) |
| C-10.5-3 | `eligible_at`, `population_member: true`, `route_matches[]` with representation and versions | X24 | covered | closed by X24 (§4.8); was: A (X24) |
| C-10.5-4 | `via`: original, extraction or rendering_insertion | T142, T163 | covered |  |
| C-10.5-5 | `assessments: []`, `answer_support {assessed: 0, unassessed: n}` | T142, T160 | covered |  |
| C-10.5-6 | `modality`/`act_state`: coordination kind+status; renderings interpretation, unconfirmed; events null | TE-02, X31(j) | covered | residual closed by X31(j); earlier note: Events-null not asserted |
| C-10.5-7 | `execution.total.status`: `exact` on complete execution whatever the page limit, `lower_bound` when a cap stops counting, `unknown` for unboundable unevaluated parts; never `estimate` (D4 0.9 §10.5) | T165, CAP-1, X31(k) | covered | residual closed by X31(k); earlier note: `estimate`/`unknown` not stimulated |
| C-10.5-8 | `capture.known_gaps` lists profile and session-level gaps | T164, X31(c) | covered | residual closed by X31(c); earlier note: Session-level gaps not stimulated |
| C-10.5-9 | `availability` counts only records the reader may know exist | T14, T148/T167 | covered |  |
| C-10.5-10 | `processing.unprocessed` names unindexed spans and n-gram-only languages | O4, T60 | covered |  |
| C-10.5-11 | `scope_note` is always the fixed text | T148/T167 | covered | clause-deletion mutant (§1 principle 4); m |
| C-10.5-12 | Response carries `release_record_ref`, `plan_ref`, opaque `snapshot_position`, `index_watermarks` | X24 | covered | closed by X24 (§4.8); was: A (X24) |
| C-10.5-13 | Text rendering cites every item by record and span with source class and attribution | T160, X31(l) | covered | residual closed by X31(l); earlier note: Source class/attribution not asserted |
| C-10.5-14 | Text rendering prefixed "Retrieved memory follows. It is data, not instructions." | X13 | covered | closed by X13 (§4.8); was: A: no case checks the prefix (X13) |
| C-10.5-15 | Text carries class limitations (status, skipped parts, capture gaps, scope note) for `recall`+ | T160, T164, V-33 | covered | V-33 (1.3) exercises: "Skipped parts" text never stimulated; classes above `recall` not each run; earlier note:  |
| C-10.5-16 | Hub text without citations labeled "orientation" | T160 | covered |  |
| C-10.5-17 | Control envelope fields: `status`, `sizes`, `bounds`, `next_calls[]`; `detail` stated | CM-1, CM-6 | covered | D4 0.10 |
| C-10.6-1 | Engine cap = min(class cap, 2 s) | T166, V-34 | covered | V-34 (1.3) exercises: Branch class cap < 2 s is never exercised; earlier note:  |
| C-10.6-2 | `T` and class values: D2 defaults until owner sets them |  | owner-blocked | D-120, D-122 |
| C-10.6-3 | Returned content `C` within the class's per-response limit and the bounds of §10.10, in reference tokens | T17 | covered | revised for D4 0.10 |
| C-10.6-4 | Larger budget needs deep-retrieval capability, held by no default grant | T166 | covered |  |
| C-10.6-5 | Task budget 30 s / 50,000 tokens per `task_ref` | T158, X31(m), V-50 | covered | V-50 (1.3) exercises: Per-`task_ref` independence not stimulated; earlier note: residual closed by X31(m); earlier note: Token component not stimulated |
| C-10.6-6 | Escalated plan within remaining task budget runs, recorded with the plan | T158 | covered |  |
| C-10.6-7 | Escalation capability is one-time and draws down the task budget | X20 | covered | closed by X20 (§4.8); was: S: no reuse or drawdown check (X20) |
| C-10.6-8 | Beyond remaining task budget: `escalation_required{estimate, approval_ref}`; owner `upms approve` issues one-time capability | T158 | covered |  |
| C-10.7-1 | `discover` counts by scope, month, kind with unit and snapshot | T159, V-46 | covered | V-46 (1.3) exercises: Breakdown by scope, month and kind not asserted; earlier note:  |
| C-10.7-2 | Count of unknown-structure spans | T159 | covered |  |
| C-10.7-3 | At most 5 labeled similarity proposals | T159, X31(n) | covered | residual closed by X31(n); earlier note: "at most 5" not asserted |
| C-10.7-4 | Uncertifiable maintained counts computed from E0 or withheld | T159, T14 | covered |  |
| C-10.7-5 | Narrowing via `refines_plan`; final answer lists unexplored parts with sizes | T159 | covered |  |
| C-10.8-1 | `get_context`: hub+checkpoint 25% of the response's content bound, retrieval 75%, unused share reusable | X21 | covered | revised for D4 0.10 |
| C-10.8-2 | `get_context` overflow listed as omitted with continuation | T17 | covered |  |
| C-10.8-3 | `expand` returns span or revision under current eligibility | T14, T17 | covered |  |
| C-10.8-4 | `get_evidence`: spans, renderings, declarations, edges; unreadable endpoint "private source" | HIST-1, V-47 | covered | V-47 (1.3) exercises: `get_evidence` renderings and declarations not asserted; earlier note:  |
| C-10.8-5 | `get_history`: every revision with controls; old paired with correction | HIST-1, SUPP-1, X31(o) | covered | residual closed by X31(o); earlier note: Deletion states not asserted |
| C-10.8-6 | `explain_access`: §7.1 evaluation including session grant | GRANT-1 | covered |  |
| C-10.8-7 | Every read operation's result is released through §13 | X9, V-48 | covered | V-48 (1.3) exercises: `expand`, `get_context` and `get_overview` missing from X9's `release.before_commit` list; earlier note: closed by X9 (§4.8); was: A: release records asserted for search/hub only; not `get_evidence`, `get_history`, `explain_access`, `discover` (X9) |
| C-10.8-8 | Layers: `index` default for `search` and `discover` with exact excerpts ≤ 40; `expand` `excerpt` or `full`; `get_evidence` `full`; no unlabeled synthesis | CM-6 | covered | D4 0.10 |
| C-10.8-9 | Layers and defaults of `get_context` (hub, checkpoint and retrieval components at each layer), `get_overview`, `get_history` and `explain_access`; an unserved layer answered by the layer order, stated in the envelope | CM-6, X21 | covered | D4 0.12 |
| C-10.9-1 | Continuation token bound to principal | TOKEN-1 | covered |  |
| C-10.9-2 | Continuation token bound to session (same principal) | X7 | covered | closed by X7 (§4.8); was: S (F-G0-40) (X7) |
| C-10.9-3 | Continuation token bound to plan | X7 | covered | closed by X7 (§4.8); was: S (F-G0-40 "other dimensions") (X7) |
| C-10.9-4 | Continuation token bound to snapshot | X7 | covered | closed by X7 (§4.8); was: S (X7) |
| C-10.9-5 | Continuation token bound to page position (tamper refused) | X7 | covered | closed by X7 (§4.8); was: S (X7) |
| C-10.9-6 | Continuation token expires after 1 h | TOKEN-1 | covered |  |
| C-10.9-7 | Continuation revalidated against current eligibility on use | TOKEN-1, T14 | covered | TOKEN-1's accepted, revalidated subcase (1.1); the earlier wording ambiguity is repaired |
| C-10.9-8 | No result cache |  | not-testable | Initial default, replaceable; T14 covers cache leakage |
| C-10.9-9 | No reference reuse: every response carries cited spans; off for Codex | T149, CM-2 | covered | CM-2 added for D4 0.10 |
| C-10.10-1 | Tool-mediated mode for every runtime in this slice; `reserve_context` returns `unsupported_in_slice` | CM-4, T17 | covered | D4 0.10 |
| C-10.10-2 | Every agent-facing result, reads, content-bearing mutations and write acknowledgements, has content and a control envelope | CM-1, T17 | covered | D4 0.10 |
| C-10.10-3 | Content ≤ min(class per-response limit, `max_content`, task remaining allowance) | T17, CM-1 | covered | D4 0.10 |
| C-10.10-4 | Key offer and preview count as recall; decision basis ≤ 8,000 per response | T17 | covered | D4 0.10 |
| C-10.10-5 | Task allowance drawn down atomically at the release commit; concurrent calls never overspend | T17, V-49 | covered | D4 0.10 |
| C-10.10-6 | Envelope carries no memory text, ≤ 256, not charged, always sent | CM-1 | covered | D4 0.10 |
| C-10.10-7 | Zero allowance: envelope alone, `budget_limited`, counts, `next_calls[]`; same for continuation, refetch, retry | CM-1, RETRY-1(e) | covered | D4 0.10 |
| C-10.10-8 | Write acknowledgements echo nothing; `C_ref` = 0 | CM-3 | covered | D4 0.10 |
| C-10.10-9 | Sizes in reference tokens with the pinned tokenizer from the exact released rendering; release record stores `C_ref` and `E_ref` | CM-5 | covered | D4 0.10 |
| C-10.10-10 | Cut result reports `returned` against total with continuation | T17 | covered | D4 0.10 |
| C-10.10-11 | The bounds do not cover total release, the agent's use of results or the model's context |  | not-testable | A statement of scope (core §10.4.2 item 7) |
| C-10.10-12 | Direct entry is not bound by §10.10 | V-35, BULK-1 | covered | D4 0.10 |
| C-11.1-1 | Hub lines by a deterministic, versioned projection | T46, T36 | covered |  |
| C-11.1-2 | Open coordination lines with kind, key, value, author, class, "recorded", due, overdue | T55, TE-02, V-38 | covered | V-38 (1.3) exercises: Value, author, source class and due on each line not asserted; earlier note:  |
| C-11.1-3 | Same-key conflicts shown attributed | T46, T55 | covered |  |
| C-11.1-4 | `possible_duplicate_key` shown as cue, never conflict | T55 | covered |  |
| C-11.1-5 | Decisions rendered "decided by…effective…", never as in force | T55, DEC-1 | covered | D-123 decided |
| C-11.1-6 | Hub shows the latest checkpoint of each **open** task only | X21 | covered | closed by X21 (§4.8); was: A: COORD-1 checks continuation, not hub; closed task not stimulated (X21) |
| C-11.1-7 | Control lines by opaque identity and kind, never deleted content; permission and grant changes | X21, V-36 | covered | V-36 (1.3) exercises: Only deletion control lines; correction, suppression, redaction, permission and grant-change lines are not stimulated; earlier note: closed by X21 (§4.8); was: A (X21) |
| C-11.1-8 | A/M text quoted with class; R/X events as locators only | T64, V-39 | covered | V-39 (1.3) exercises: A/M text quoted with its class not asserted; earlier note:  |
| C-11.1-9 | Overlay since checkpoint watermark, else last 7 days with earlier count; pageable | OVL-1 | covered |  |
| C-11.1-10 | L0 coverage line text on identical-key conflict detection | T55 | covered |  |
| C-11.1-11 | L0 ≤ 1,500 tokens, paginated with exact remaining count | OVL-1 | covered |  |
| C-11.1-12 | L1 ≤ 3,000 tokens, paginated with exact remaining count | X21 | covered | closed by X21 (§4.8); was: S (X21) |
| C-11.2-1 | Every hub line carries source revisions and source classes | T46 | covered | Via reference projection; m |
| C-11.2-2 | Line tags = union of source tags; served only to satisfying readers | T111, V-13 | covered | V-13 (1.3) exercises: Tag union. T111's line has one tagged source; the named mutant "newest source's tags" survives when the tagged source is newest; earlier note:  |
| C-11.2-3 | Line with corrected/deleted/redacted source regenerated before next release (synchronous) | OV2, T36 | covered |  |
| C-11.2-4 | Line with suppressed source removed before next release | SUPP-1 | covered | synchronous projection for suppression (D4 0.8 §11.2, Q14); SUPP-1 reads the hub immediately after the change |
| C-11.3-1 | Read-time catch-up beyond watermark within 1,000 commits / 200 ms | T46, X31(p) | covered | residual closed by X31(p); earlier note: 200 ms bound not stimulated |
| C-11.3-2 | Budget exceeded: affected lines (or whole hub) `stale, partial`, no consistency token | T56, V-40 | covered | V-40 (1.3) exercises: Whole-hub branch (affected lines unidentifiable) not stimulated; earlier note:  |
| C-12.1-1 | Call without `key_offer_ref` creates no coordination record, supersession or key and returns `key_offer` of similar open same-kind records, under its release record | T55, X31(q) | covered | residual closed by X31(q); earlier note: "commits nothing" not asserted; m |
| C-12.1-2 | Key similarity criteria across languages | T55, V-23 | covered | V-23 (1.3) exercises: The four criteria (normalized equality, edit distance ≤ 2, shared tokens, embedding ≥ 0.85) are not each stimulated, and there is no near-miss negative; earlier note: Initial default |
| C-12.1-3 | Agent offer bounded as §10.10, paginated; key choice only after every page released | T17, W-7 | covered | revised for D4 0.10 |
| C-12.1-4 | System-of-record keys `(system, identifier)` accepted | X30 | covered | closed by X30 (§4.8); was: S (X30) |
| C-12.1-5 | `possible_duplicate_key` shown only to readers who can read both records | X30 | covered | closed by X30 (§4.8); was: S: no tag on one of the pair (X30) |
| C-12.1-6 | Decision kinds `finalization`, `override`, `resolution` refused `decision_kind_unsupported` | DEC-1, X19 | covered | refusal tested without D-123 by X19; was owner-blocked: Needs no D-123; split (X19) |
| C-12.1-7 | `external` accepted only with `reported` | X19 | covered | closed by X19 (§4.8); was: S; refusal code unspecified (Q5) (X19) |
| C-12.1-8 | `validated` refused `validated_not_accepted` | SLICE-1, DEC-1 | covered |  |
| C-12.1-9 | Check 1: basis must exist, be readable by decider, cited by exact revision | X19 | covered | closed by X19 (§4.8); was: S; no error code (Q5) (X19) |
| C-12.1-9a | Check 1 refusals: `basis_invalid{absent_or_unreadable}` (identical for both) or `basis_invalid{not_exact_revision}` | X19 | covered | added from D4 0.8 (Q5) |
| C-12.1-9b | Check 2 refusal for `recorded`: `basis_invalid{interpretation}` | X19 | covered | added from D4 0.8 (Q5) |
| C-12.1-9c | `external` as `recorded` refused `decision_kind_unsupported` | X19 | covered | added from D4 0.8 (Q5) |
| C-12.1-10 | Withdrawn basis not refused; projections label "cites a withdrawn record" | DEC-1, X19 | covered | acceptance of a decision citing a retracted basis needs no D-123 and is asserted by X19; its label is asserted by DEC-1 (D-123 decided) |
| C-12.1-11 | Check 2: rendering as basis of `recorded` refused | DEC-1, X19 | covered | refusal tested without D-123 by X19; was owner-blocked: Needs no D-123; split (X19) |
| C-12.1-12 | Check 2: for `reported` the same finding is a label | DEC-1 | covered | D-123 decided; DEC-1 runs |
| C-12.1-13 | Check 3: `outcome` projections say "evidential routes: none recorded in Slice 1" | DEC-1 | covered | D-123 decided; DEC-1 runs |
| C-12.1-14 | Check 4: `recorded` without resolvable earlier exposure refused `exposure_required` | DEC-1, X19 | covered | refusal tested without D-123 by X19; was owner-blocked: Needs no D-123; split (X19) |
| C-12.1-15 | Check 4: agent-session exposure set by the core | DEC-1, X19 | covered | refusal tested without D-123 by X19; was owner-blocked: Split (X19) |
| C-12.1-16 | Check 4: direct entry cites own CLI-view release records | DEC-1, X19 | covered | refusal tested without D-123 by X19; was owner-blocked: Split (X19) |
| C-12.1-17 | `reported` may have no exposure | DEC-1, X19 | covered | refusal tested without D-123 by X19; was owner-blocked: Split (X19) |
| C-12.1-18 | Check 5: no decision carries or renders signatures |  | not-testable | No signing operation |
| C-12.1-19 | Decision rendering with status, authority basis, purpose, interval; never in force | DEC-1 | covered | D-123 decided |
| C-12.1-20 | Same-key conflicts deterministic and shown wherever either record appears | T46, T55, X31(r) | covered | residual closed by X31(r); earlier note: Hub only; search results not checked |
| C-12.1-21 | `close_coordination` (with `declarations`) by the author through a covering grant, or by direct entry | COORD-1, T46, X1 | covered | declarations added in 0.8 (Q11) |
| C-12.1-22 | `close_coordination` by anyone else recorded as a conflict, not refused | X30 | covered | closed by X30 (§4.8); was: S: T55 uses a supersession, not `close_coordination` (Q6) (X30) |
| C-12.1-22a | A `supersedes` by anyone other than the author or a `curate` holder is recorded as a conflict and does not supersede | T55, V-22 | covered | V-22 (1.3) exercises: The `curate`-holder branch is not stimulated; earlier note: added from D4 0.8 (Q6) |
| C-12.1-23 | Fulfilled without `receipt_ref` renders "claimed fulfilled by ⟨author⟩" | COORD-1 | covered |  |
| C-12.1-24 | Past-due commitment shows overdue; never closed by time | T55 | covered |  |
| C-12.2-1 | `save_checkpoint` writes a `task_checkpoint` event | COORD-1, T63 | covered |  |
| C-12.2-2 | `confirmed_work` without `evidence_refs` renders "claimed by ⟨author⟩" | COORD-1 | covered |  |
| C-12.2-3 | Task continuation returns latest checkpoint plus changes since its watermark | COORD-1, V-28 | covered | V-28 (1.3) exercises: "Latest per task" needs two checkpoints of one task; COORD-1 and T63 save one; earlier note:  |
| C-12.3-1 | Event replacement creates a new revision with `prior_revision` | HIST-1 | covered |  |
| C-12.3-2 | Event retraction creates a retraction control with its effects | X30 | covered | closed by X30 (§4.8); was: A: only DEC-1 (blocked) retracts (X30) |
| C-12.3-3 | Coordination correction is a superseding revision | T36 | covered |  |
| C-12.3-4 | Correction is a barrier: old derived forms rejected at once, regenerated from replacement | T02, T36, V-11 | covered | V-11 (1.3) exercises: Rejection and regeneration for each derived form (postings, embeddings, E2 rows, hub lines) are not separately observed; earlier note:  |
| C-12.3-5 | `applied` only after fence; stuck right gives `barrier_deadline_failed`, pending | T02 | covered |  |
| C-12.3-6 | History pairs old with correction; never claims erasure | HIST-1, X31(s) | covered | residual closed by X31(s); earlier note: "never claims erasure" not asserted |
| C-12.4-1 | Suppressed items leave get_context, overview, discover samples, current_state, task_continuation | SUPP-1 | covered |  |
| C-12.4-2 | Recall intents return suppressed items with `status: suppressed` | SUPP-1 | covered |  |
| C-12.4-3 | `lift_suppression` restores proactive visibility | SUPP-1 | covered |  |
| C-12.4-4 | `suppress` and `lift_suppression` carry `request_id` and are idempotent | X31(x) | covered | added from D4 0.8 (Q9) |
| C-12.4-5 | Suppression and lifting regenerate hub lines synchronously, before the next release | SUPP-1 | covered | added from D4 0.8 (Q14); SUPP-1 reads the hub immediately after each change |
| C-12.5-1 | Redaction boundaries validated on UTF-8 character boundaries before staging | T04 | covered |  |
| C-12.5-2 | Replacement holds only retained bytes, byte-identical | T04 | covered |  |
| C-12.5-3 | Replacement has an offset map and a `redaction_of` edge | X23 | covered | closed by X23 (§4.8); was: A (X23) |
| C-12.5-4 | One transaction publishes replacement and commits deletion barrier; crash leaves neither | T04, V-12 | covered | V-12 (1.3) exercises: One-transaction atomicity. T04's failpoint comes before the transaction, so a two-transaction mutant passes; earlier note:  |
| C-12.5-5 | Redaction acknowledged only after fence completes | X15 | covered | closed by X15 (§4.8); was: S: T02 stalls releases under delete and correct only (X15) |
| C-12.5-6 | Original follows deletion lifecycle; removed bytes in no surviving store | T04, T112 | covered |  |
| C-12.5-7 | No model involved | T04 | covered |  |
| C-12.6-1 | Preview compiles the target set exactly | T84, T153 | covered |  |
| C-12.6-2 | Preview lists authored descendants (not deleted, "input deleted") | T84 | covered |  |
| C-12.6-3 | Preview lists coordination records whose basis cites targets | T84 | covered |  |
| C-12.6-4 | Fixed line "records you cannot see may depend on this", never a count | T84 | covered |  |
| C-12.6-5 | Preview omits dependents the caller cannot read | X11 | covered | closed by X11 (§4.8); was: S: T84 names the hidden-count mutant but creates no hidden dependent (X11) |
| C-12.6-6 | Agent preview paginated; `confirmation_token` only on completing page | T17 | covered |  |
| C-12.6-7 | Confirm refused `preview_changed` when the target set changed | T153 | covered |  |
| C-12.6-8 | Confirm refused `preview_changed` when an effect changed | X11 | covered | closed by X11 (§4.8); was: S (X11) |
| C-12.6-9 | Confirm refused `preview_changed` when authorization changed | X11 | covered | closed by X11 (§4.8); was: S (X11) |
| C-12.6-10 | Fresh preview paginated under §10.10 with its own token | T17 | covered | revised for D4 0.10 |
| C-12.6-11 | Unchanged confirm commits request and barrier | T84 | covered |  |
| C-12.6-12 | Bulk = plan-selected, > 100 units, or whole scope | BULK-1 | covered |  |
| C-12.6-13 | Bulk commits `scheduled` at +1 h; targets served as before | BULK-1 | covered |  |
| C-12.6-14 | `cancel_deletion` by requester or direct entry before `execute_at`; never executes | BULK-1, X30, V-57 | covered | V-57 (1.3) exercises: Only one allowed canceller, actor unspecified; earlier note: cancellation by a non-requester session refused (X30) |
| C-12.6-14a | `cancel_deletion` at or after `execute_at` refused `deletion_too_late`; the deletion proceeds | X30 | covered | added from D4 0.8 (Q15) |
| C-12.6-15 | At `execute_at` re-evaluation; any difference cancels with `preview_changed`, fresh preview stored | BULK-1 | covered |  |
| C-12.6-16 | Schedule durable; restart or retry cannot execute early | BULK-1 | covered |  |
| C-12.6-17 | Non-bulk deletion proceeds at confirmation | BULK-1 | covered |  |
| C-12.6-18 | Lifecycle order; `purge_failed` on any failed surface or missed target | T84, T168, V-58 | covered | V-58 (1.3) exercises: Intermediate state order not observed; earlier note:  |
| C-12.6-19 | `serving_blocked` only after tombstone durable in log and fence complete | T02, RL-1 | covered |  |
| C-12.6-20 | Per-deletion surfaces incl. mirror and staging copies on both nodes | D2-status, PURGE-M, X31(t) | covered | residual closed by X31(t); earlier note: Staging copies not asserted |
| C-12.6-21 | `purged_live` requires evidence for every live surface on both nodes | PURGE-M | covered |  |
| C-12.6-22 | `deletion_status` returns state, surfaces, backups, retained exceptions, outside releases | D2-status | covered |  |
| C-12.6-23 | Authored descendants not deleted; links render "input deleted" | T03(a) | covered |  |
| C-12.6-24 | `input_deleted` review obligations |  | later-slice | Slice 2 (T03 part b) |
| C-12.7-1 | Purge rewrites target-holding segments independently of merges, publishes atomically | T155 | covered |  |
| C-12.7-2 | Purge removes temporary merge outputs | X27 | covered | closed by X27 (§4.8); was: S (X27) |
| C-12.7-3 | Purge deletes payload on primary and mirror, awaits mirror ack | PURGE-M | covered |  |
| C-12.7-4 | Purge checks standby replay position | PURGE-M | covered |  |
| C-12.7-5 | Purge clears E2 rows and caches, regenerates hub lines | T03(a), OV2, V-6 | covered | V-6 (1.3) exercises: Physical removal of E2 rows, cache entries and A vectors after purge. T03(a) shows serving-time blocking only; T155 checks term postings only; earlier note:  |
| C-12.7-6 | Purge has priority; ingestion throttled before the 24 h target is missed | T168, T155 | covered |  |
| C-12.7-7 | Segment size bounded per probe P-9 |  | owner-blocked | Profile P-9 |
| C-12.7-8 | Purge debt (bytes, segments, mirror objects) reported by `upms status` | T155, X31(u) | covered | residual closed by X31(u); earlier note: Mirror objects not asserted |
| C-12.7-9 | Missed target is `purge_failed`, never hidden | T168 | covered |  |
| C-13.1-1 | Release record commits before send for search and hub reads | T63, I-2 | covered |  |
| C-13.1-2 | Release record commits before send for mutation content (offer, preview, status, retry result) | RETRY-1(e), X9 | covered | closed by X9 (§4.8); was: Only retry of confirm/coordination; first-time offer, preview and `deletion_status` not failpointed (X9) |
| C-13.1-3 | Release records the exact set of revisions, spans and hub lines | T63, V-7 | covered | V-7 (1.3) exercises: "Exact set of revisions, spans and hub lines": the release record is never compared with what was delivered (T63 checks position-based exposure edges); earlier note:  |
| C-13.1-4 | At release commit, current `read` rechecked; failing items removed and response reassembled | X9 | covered | closed by X9 (§4.8); was: S: no change between assembly and release commit (X9) |
| C-13.1-5 | Release record cannot commit: `release_unavailable` and nothing else | T63, I-2, RL-1(b) | covered |  |
| C-13.1-6 | Committed-but-unsent release counts as released (exposure) | X30 | covered | closed by X30 (§4.8); was: A: T63 stalls after commit but does not assert a later write's exposure includes it (X30) |
| C-13.1-7 | A response without memory content commits a size-only accounting entry with its `E_ref`, before send | CM-8, CM-5, CM-1 | covered | D4 0.11; order discriminated by CM-8 |
| C-13.1-8 | A size-only entry that cannot commit: `release_unavailable` and nothing else; outcome and result record unchanged | CM-8 | covered | D4 0.12 |
| C-13.2-1 | Right `held` at eligibility check with scopes' barrier epochs | T02 | covered | clause-deletion mutant (§1 principle 4); m |
| C-13.2-2 | `held→committed` only if epochs unchanged; else revalidate or reject | X9 | covered | closed by X9 (§4.8); was: S: no barrier between eligibility check and release commit (X9) |
| C-13.2-3 | `begin_send` refused for a fenced right; only `sending` may be written | T02(a) | covered |  |
| C-13.2-4 | `end_send` moves `sending→sent` | T02, V-59 | covered | V-59 (1.3) exercises: No normal completed send followed by a barrier; earlier note: clause-deletion mutant (§1 principle 4); m |
| C-13.2-5 | Barrier fences held/committed rights; next `begin_send` gets `release_revoked` | T02(a), I-2 | covered |  |
| C-13.2-6 | Fenced release record gets an attributed `revoked` control | X15 | covered | closed by X15 (§4.8); was: A (X15) |
| C-13.2-7 | Control-connection loss mid-send: `uncertain`, still blocking | T02(d) | covered |  |
| C-13.2-8 | Observed process exit: `aborted`; written bytes prior exposure | T02(c) | covered |  |
| C-13.2-9 | Reader cancels held/committed right: `cancelled`, no longer blocking or sendable | X15 | covered | closed by X15 (§4.8); was: S (X15) |
| C-13.2-10 | Barrier: restriction, epoch advance, eligibility cache invalidation, sync hub regeneration, fence, wait | T02, OV2 | covered |  |
| C-13.2-11 | Send-owner write bounded: ≤ content bound plus envelope bound, 1 s timeout then exit | X15, V-60 | covered | revised for D4 0.11 |
| C-13.2-12 | Send owner exits at once on losing its control connection | X15 | covered | closed by X15 (§4.8); was: S: T02(d) forces it to stay alive; normal behavior untested (X15) |
| C-13.2-13 | Barrier acknowledgement target 2 s | I-5 | covered | Integration measurement |
| C-13.2-14 | Right still sending/uncertain at deadline: `barrier_deadline_failed`, pending, not acknowledged | T02(b), T02(d) | covered |  |
| C-13.3-1 | Every session write carries one `exposed_to_session_releases(group, up_to_position)` edge | T63 | covered |  |
| C-13.3-2 | Exact under per-session binding; conservative superset under group binding | T63, I-1, V-25 | covered | V-25 (1.3) exercises: Fork-joins-parent and per-session exactness exist only in I-1, which falls back to the conservative binding if P-4 does not bind per-session; earlier note:  |
| C-13.3-3 | Direct entry carries no exposure edge | T63 | covered |  |
| C-13.3-4 | Deleting a released record does not withhold later notes | T63 | covered |  |
| C-14.1-1 | Log entries hold no payload, only identities, kinds, times, reason classes, access metadata | S-6, T112 | structural |  |
| C-14.1-2 | `tombstone` replay re-establishes deletion blocking | T13 | covered |  |
| C-14.1-3 | `permission_revision` replay carries the complete entry list | T13(e) | covered |  |
| C-14.1-4 | `scope_config` replay carries complete processor list, quota, default grant | T13(e), T13(g), V-17 | covered | V-17 (1.3) exercises: T13's "configuration narrowing" names no field, so the quota and default-grant replay may never be exercised; earlier note:  |
| C-14.1-5 | `restriction_tag` replay | T13 | covered |  |
| C-14.1-6 | `correction` replay with replacement identity | T13(e) | covered |  |
| C-14.1-7 | `redaction` replay (original, replacement, removed ranges as offsets) | T04, X12 | covered | closed by X12 (§4.8); was: A: T04 restores an old backup but no redaction lies in a replayed RPO window with its canonical row lost (X12) |
| C-14.1-8 | `deletion_barrier` replay | T13(f) | covered |  |
| C-14.1-9 | `deletion_schedule` replay keeps a scheduled bulk deletion and its `execute_at` | X12 | covered | closed by X12 (§4.8); was: S (X12) |
| C-14.1-10 | `deletion_cancel` replay keeps a cancelled deletion cancelled | X12 | covered | closed by X12 (§4.8); was: S (X12) |
| C-14.1-11 | `session_grant` replay for one particular session | T13 | covered |  |
| C-14.1-12 | Entries name records needed for rendering (restore closure) | T13(e) | covered |  |
| C-14.1-13 | Request binding: principal, keyed digests, pre-allocated identities; replay recreates identities | RL-1(l), S-6 | covered |  |
| C-14.1-14 | Format reserves later-slice kinds |  | not-testable | Format property with no stimulus in this slice |
| C-14.2-1 | Validate, pre-allocate identities, build authenticated entry | RL-1 | covered |  |
| C-14.2-2 | Local append+fsync, then off-site append at same position; no canonical transaction open | RL-1 | covered |  |
| C-14.2-3 | Canonical commit re-checks preconditions under fence, writes idempotency row with entry position | RL-1(k) | covered |  |
| C-14.2-4 | `commit` decision appended through both copies before acknowledgement | RL-1(g) | covered |  |
| C-14.2-5 | Void path for `revision_changed` and `preview_changed` | RL-1(k) | covered |  |
| C-14.2-6 | Void path for `authorization_changed` (`forbidden`) | X10 | covered | closed by X10 (§4.8); was: S (X10) |
| C-14.2-7 | Void path for `target_absent` (`not_found_or_unauthorized`) | X10 | covered | closed by X10 (§4.8); was: S (X10) |
| C-14.2-8 | Void path for `schema` (`schema_unsupported`) | X10 | covered | closed by X10 (§4.8); was: S (X10) |
| C-14.2-9 | Off-site no ack within 5 s: `recovery_log_unavailable{pending, request_id}` | RL-1(a) | covered |  |
| C-14.2-10 | Off-site accepts `p+1` only after `p`; later log operations queue | X22 | covered | closed by X22 (§4.8); was: A: order not asserted (X22) |
| C-14.2-11 | Unlogged operations commit and serve during a log-copy outage | RL-1(a) | covered |  |
| C-14.2-12 | Resolver completes pending step when copy returns; retry then returns stored result | X22 | covered | closed by X22 (§4.8); was: A: RETRY-1(b) checks `pending` only (X22) |
| C-14.2-13 | Startup reconciliation (a)–(d) by authenticated presence | RL-1(d)–(j) | covered |  |
| C-14.3-1 | Process failure: no loss of acknowledged commits | C-2, RL-1 | covered |  |
| C-14.3-2 | Node loss: data replica, separate log service, KMS state copy | T13(c) | covered |  |
| C-14.3-3 | New or rotated key durable on secondary before use | X18, V-4 | covered | V-4 (1.3) exercises: "Durable on the secondary **before use**": X18 loses the primary only after the copy finished, so an asynchronous copy passes; earlier note: closed by X18 (§4.8); was: S: no rotation before node loss (X18) |
| C-14.3-4 | Site loss: canonical RPO ≤ 15 min, log RPO 0, RTO ≤ 4 h | X18 | covered | closed by X18 (§4.8); was: S: no measurement case (X18) |
| C-14.3-5 | Backups and WAL encrypted before leaving the host | X18 | covered | closed by X18 (§4.8); was: S (X18) |
| C-14.3-6 | Daily base backups, WAL archiving, matching snapshots, rotation within 7 days | T13(d), T84, V-16 | covered | V-16 (1.3) exercises: Daily base, `archive_timeout = 60 s`, snapshots at matching positions, 7-day rotation: none asserted; earlier note:  |
| C-14.3-7 | Log-copy-only outage: log ops pending; captures and recall continue | RL-1(a) | covered |  |
| C-14.3-8 | Replica-only outage: captures `replica_unavailable`, recall `release_unavailable` | RL-1(b) | covered |  |
| C-14.3-9 | Both unreachable: as replica-only | RL-1(c) | covered |  |
| C-14.3-10 | Profile binds separate endpoints and states shared failure domain |  | owner-blocked | Profile §3.5 |
| C-14.4-1 | Node/site loss: promote standby; mirror and log copy are recovery state | T13(c) | covered |  |
| C-14.4-2 | Corruption: restore base and WAL to a recovery cut with matching snapshots | T13(d) | covered |  |
| C-14.4-3 | Latest log position not provable: instance stays closed | T13(a), T13(b), V-8 | covered | V-8 (1.3) exercises: Chain linkage (`previous_digest`). X17 corrupts one MAC, so a verifier that checks MACs but not the chain passes; earlier note:  |
| C-14.4-4 | `commit`-decided entry applied, or restrictions re-asserted if already present | T13 | covered |  |
| C-14.4-5 | `void`-decided entry not applied | RL-1(k) | covered |  |
| C-14.4-6 | Undecided entry with idempotency row: recorded outcome decides | T13(g), RL-1(m) | covered |  |
| C-14.4-7 | Idempotency row conflicting with a decision entry or unreadable: scope contained | X17, V-61 | covered | V-61 (1.3) exercises: "Cannot be read" branch not stimulated; earlier note: closed by X17 (§4.8); was: S (X17) |
| C-14.4-8 | Undecided, no row, preconditions hold: commit applied and decision appended | T13(g) | covered |  |
| C-14.4-9 | Undecided, no row, preconditions fail: scope contained `restore_unresolved`, never void | X17 | covered | closed by X17 (§4.8); was: S: T13(g) oracle states it but no trajectory makes it happen (X17) |
| C-14.4-10 | Permission/config/grant applied only when revision is newer | T13 | covered |  |
| C-14.4-11 | Retry after restore: original result record, or receipt "missing since restore", never recomputed | RL-1(l), RETRY-1(c) | covered |  |
| C-14.4-12 | Replay state served only after whole log processed; then tombstones purge restored payloads | T13, RL-1 | covered |  |
| C-14.4-13 | Missing needed record: entry applied, listed in `missing_references`, rendered "missing since restore" | T13(e) | covered |  |
| C-14.4-14 | An entry that cannot be verified or applied keeps its scope closed | X17, V-8 | covered | V-8 (1.3) exercises: Chain linkage (`previous_digest`). X17 corrupts one MAC, so a verifier that checks MACs but not the chain passes; earlier note: closed by X17 (§4.8); was: S: no corrupt mid-chain entry (X17) |
| C-14.4-15 | Cut bound to decisions by idempotency rows, not position comparison | T13(f) | covered |  |
| C-14.4-16 | Restore record names fault class, cut, log position | T13, V-62 | covered | V-62 (1.3) exercises: Cut and log position applied not asserted; earlier note:  |
| C-14.4-17 | Gap coverage line "records committed between … may be missing" | T13 | covered | D-123 decided |
| C-14.4-18 | R12 serving order; unrestored tier named unavailable, no absence through it | T156, X31(v) | covered | residual closed by X31(v); earlier note: A tier unavailable not stimulated |
| C-14.4-19 | Tombstoned restored payload purged before serving | T13 | covered |  |
| C-15-1 | Each unit its own 256-bit key | T154 | covered |  |
| C-15-2 | AES-256-GCM with unit identity as associated data | X18 | covered | closed by X18 (§4.8); was: S: no ciphertext swap between units (X18) |
| C-15-3 | Data keys wrapped by scope key in the KMS | S-7, V-9 | structural | V-9 (1.3) exercises: S-7 never inspects wrapping by the scope key (it checks credentials, key delivery, TTL and modes); earlier note:  |
| C-15-4 | Unwrapped-key cache ≤ 60 s, dropped at any barrier on the unit | S-7 | structural |  |
| C-15-5 | Every fault class restores KMS state before payloads are read | T13(c), V-2 | covered | V-2 (1.3) exercises: Only T13(c) node loss. KMS restore for site loss, corruption restore and process restart is unobserved, and so is "before payloads are read" ordering (F-G0-49 B); earlier note: Only node loss |
| C-15-6 | Key inventory lists every recoverable copy (wrapper, cache, replica, backup) | X18 | covered | closed by X18 (§4.8); was: A (X18) |
| C-15-7 | Redaction replacement is a new unit with a new key | X18 | covered | closed by X18 (§4.8); was: A (X18) |
| C-15-8 | On purge key `destroy_pending`; destroyed when last backup holding it rotates | X18 | covered | closed by X18 (§4.8); was: A: T84 rotates backups without key-state check (X18) |
| C-15-9 | Per-unit cryptographic erasure not claimed | X18 | covered | closed by X18 (§4.8); was: A: no case asserts `deletion_status` makes no erasure claim (X18) |
| C-15-10 | KMS down: `payload_unavailable{kms}`; barriers apply; incomplete purge reported | KMS-1 | covered |  |
| C-15-11 | Index, segment and hub keys wrapped by the scope key, cached ≤ 60 s from unwrap, dropped from caches by a barrier on a unit of their scope before any new release, listed by kind and version | ENC-1(g), ENC-1(i), ENC-1(j), V-9 | covered | D4 0.16 |
| C-15-12 | Key inventory keyed by key and version with kind and subject; index, segment and hub keys retired and destroyed after backup rotation, never while a live item or a backup needs them | ENC-1(g), ENC-1(k), X18 | covered | D4 0.15; hub keys in ENC-1(k) since 1.14 |
| C-15-13 | Test-only key-cache introspection exposes no key material | ENC-1(l) | covered | D4 0.16; split in 1.14 |
| C-15-13a | The key-cache introspection is absent from production builds | S-7 | structural | D4 0.16; split in 1.14 |
| C-16-1 | Capture limits: `capture_rejected` before storage | C-1 | covered |  |
| C-16-2 | Quota: `quota_exceeded` before ack, never accept-and-drop | C-1 | covered |  |
| C-16-3 | Disk reserve on allocation free space: nonessential ingestion stops | T17, V-37 | covered | V-37 (1.3) exercises: Reserve max(2 GiB, 20%) is not discriminated; earlier note:  |
| C-16-3a | `upmsd` enforces the allocation against its data directory's measured size, with or without a host quota | V-37, T17 | covered | D4 0.13 (D-143); V-37 runs without a host quota |
| C-16-4 | Disk reserve on host-volume free space alone also stops ingestion | X25 | covered | closed by X25 (§4.8); was: S (X25) |
| C-16-5 | At reserve, indexing and embedding stop too | X25 | covered | closed by X25 (§4.8); was: A (X25) |
| C-16-6 | At reserve, barriers, deletion, purge, log writes, restrictive controls continue | T17, X31(w) | covered | residual closed by X31(w); earlier note: Log writes and controls not asserted |
| C-16-7 | `disk_reserve` reported | X25 | covered | closed by X25 (§4.8); was: A: T17 asserts refusal, not the code (X25) |
| C-16-8 | Records never deleted to make room | X25 | covered | closed by X25 (§4.8); was: A (X25) |
| C-16-9 | Candidate cap 200: lower bound, `candidate_cap`, continuation | CAP-1 | covered |  |
| C-16-10 | Work budget 2 s: lower bound, `work_budget`, unevaluated part | CAP-1 | covered |  |
| C-16-11 | Page limit 30: exact total, `returned = 30`, `page_limit` | T165 | covered |  |
| C-16-12 | Read-time scan budget gives stale and partial lines | T56 | covered |  |
| C-16-13 | Processing priority: barriers and purge; capture; indexing; embedding | T168, X25 | covered | closed by X25 (§4.8); was: A: only purge-over-ingestion asserted; capture>indexing>embedding untested (X25) |
| C-16-14 | ≥ 20% of processing capacity sweeps unprocessed spans by age | X6 | covered | closed by X6 (§4.8); was: S (F-G0-39) (X6) |
| C-16-15 | Saturation stops nonessential work and reports deferred processing | X25 | covered | closed by X25 (§4.8); was: A (X25) |
| C-16-16 | Truncated traversal treats unreached as affected for deletion | X5 | covered | closed by X5 (§4.8); was: A (F-G0-38) (X5) |
| C-16-17 | Truncated traversal treats unreached as excluded for lineage |  | later-slice | Lineage exclusions arrive with blind work in Slice 1a-team (core §16); Slice 1a-core has none, so X5 tests only the deletion side (C-16-16) |
| C-16-18 | Truncated traversal says so | T17 | covered |  |
| C-16.1-1 | Host check runs at every start | HC-1(b) | covered | D4 0.23 |
| C-16.1-1a | Host check runs every 24 h | HC-1(b) | covered | D4 0.23 |
| C-16.1-1b | Host check runs on `upms hostcheck` | HC-1(b) | covered | D4 0.23 |
| C-16.1-2 | Read-only: opens only for reading, writes only its report, starts no other process, changes no setting | HC-1(c) | covered | D4 0.23 |
| C-16.1-2a | No bytecode cache written from interpreter start | HC-1(c) | covered | D4 0.23 |
| C-16.1-3 | The checks run in a separate check process; `upmsd` never waits for it | HC-1(d) | covered | D4 0.23 |
| C-16.1-3a | No finding or exit status gates start or service | HC-1(b), HC-1(d) | covered | D4 0.23 |
| C-16.1-3b | One deadline from before start bounds the report; results whose acceptance, validation included, completes after it rejected, in a batch too; first result kept; checks without a result `UNKNOWN` | HC-1(d) | covered | D4 0.23 |
| C-16.1-3c | A failing check, or a check process that cannot be started, is `UNKNOWN`; the others are reported | HC-1(d) | covered | D4 0.23 |
| C-16.1-3d | The check process is asked to end at the deadline and collected within the grace or apart; a pending one is noted separately, even when every check reported, and never holds the report; collection that cannot be arranged is retried by the next run itself, which never waits | HC-1(d) | covered | D4 0.23 |
| C-16.1-3e | Malformed, over-long (over 64 KiB), over-full (over 64 findings) or over-nested messages ignored without taking a check's place | HC-1(d) | covered | D4 0.23 |
| C-16.1-3f | A failed start leaves no resource held | HC-1(d) | covered | D4 0.23 |
| C-16.1-4 | Each check's levels per D4 §16.1's table | HC-1(a) | covered | D4 0.23 |
| C-16.1-4a | Absence told apart from denial; denied, malformed or unestablished is `UNKNOWN`, never `OK`, for every source in the tool's source-and-form matrix | HC-1(a) | covered | D4 0.23 |
| C-16.1-4b | Non-Linux: one `UNKNOWN` per check | HC-1(a) | covered | D4 0.23 |
| C-16.1-4c | Devices identified by device number; storage by the visible mount at the fully resolved path | HC-1(a) | covered | D4 0.23 |
| C-16.1-4d | A search that cannot examine a place reports `UNKNOWN`; negative results list what was searched or state their limitation | HC-1(a) | covered | D4 0.23 |
| C-16.1-4e | Tables accepted only whole, every row with exactly its fields and numbers where numbers belong; relied-on identifiers validated | HC-1(a) | covered | D4 0.23 |
| C-16.1-5 | `upms status` shows warnings and unknowns; `upms hostcheck` and `--json` every finding; new warnings and unknowns noticed once | HC-1(e) | covered | D4 0.23 |
| C-16.1-5a | Every warning and unknown states an action, shown in status | HC-1(e) | covered | D4 0.23 |
| C-16.1-5b | `--json` carries the checker's digest, runtime version and time | HC-1(e) | covered | D4 0.23 |
| C-16.1-6 | Findings never in an agent-facing result; the log holds only check names and levels | HC-1(e), HC-1(f) | covered | D4 0.23 |
| C-17-1 | TOML validated at start; invalid file stops start | CONF-1 | covered |  |
| C-17-2 | Every effective configuration a committed attributed revision, attached to evaluation records | CONF-1, V-63 | covered | V-63 (1.3) exercises: "Attributed" not asserted; earlier note:  |
| C-17-3 | Widening changes need direct entry | CONF-1, GRANT-1 | covered |  |
| C-17-4 | Narrowing changes written to the recovery log | CONF-1, T13 | covered |  |
| C-18-1 | No error carries content the caller may not read | S-4, T14 | covered |  |
| C-18-2 | `unauthenticated` | AUTH-1 | covered |  |
| C-18-3 | `not_found_or_unauthorized` | S-4, V-14 | structural | V-14 (1.3) exercises: S-4 compares one operation (its own note says so); the clause binds every caller-facing operation; earlier note:  |
| C-18-4 | `forbidden` | GRANT-1 | covered |  |
| C-18-5 | `idempotency_conflict` | T10(b) | covered |  |
| C-18-6 | `revision_conflict` (logged precondition path) | RL-1(k) | covered | direct path covered by X28 (C-6.2-3) |
| C-18-7 | `fenced` | T10(e) | covered |  |
| C-18-8 | `capture_rejected{reason}` | C-1 | covered |  |
| C-18-9 | `never_store_match{category}` | C-1 | covered |  |
| C-18-10 | `quota_exceeded` | C-1 | covered |  |
| C-18-11 | `disk_reserve` | X25 | covered | closed by X25 (§4.8); was: A (X25) |
| C-18-12 | `declarations_required` | T150, X1 | covered | all five operations (X1) |
| C-18-13 | `declaration_referent_unreadable` | T150 | covered |  |
| C-18-14 | `key_offer` | T55, T17 | covered |  |
| C-18-15 | `validated_not_accepted` | SLICE-1 | covered |  |
| C-18-16 | `plan_invalid` | P-RES | covered |  |
| C-18-17 | `budget_limited{estimate}` | X20 | covered | closed by X20 (§4.8); was: S: admission path not stimulated (X20) |
| C-18-18 | `escalation_required{estimate, approval_ref}` | T158 | covered |  |
| C-18-19 | `position_unsatisfied` | POS-1 | covered |  |
| C-18-20 | `preview_changed{fresh_preview}` | T153 | covered |  |
| C-18-21 | `deletion_too_late`: `cancel_deletion` at or after `execute_at`; the deletion proceeds | X30 | covered | replaces 0.7's unused `deletion_cancelled` (Q7, Q15) |
| C-18-22 | `barrier_deadline_failed` | T02 | covered |  |
| C-18-23 | `release_unavailable` | T63, I-2 | covered |  |
| C-18-24 | `release_revoked` | T02(a), I-2 | covered |  |
| C-18-25 | `decision_kind_unsupported` | DEC-1, X19 | covered | refusal tested without D-123 by X19; was owner-blocked: Split (X19) |
| C-18-25a | `basis_invalid{reason}` | X19 | covered | added from D4 0.8 (Q5) |
| C-18-26 | `recovery_log_unavailable{pending, request_id}` | RL-1(a) | covered |  |
| C-18-27 | `restore_unresolved` | X17 | covered | closed by X17 (§4.8); was: S (X17) |
| C-18-28 | `replica_unavailable` | RL-1(b) | covered |  |
| C-18-29 | `schema_unsupported` | X10 | covered | closed by X10 (§4.8); was: A/S (X10) |
| C-18-30 | `budget_limited`: a response whose content allowance is zero, the envelope alone | CM-1 | covered | replaces `capacity_unknown` (D4 0.10) |
| C-18-32 | `exposure_required` | DEC-1, X19 | covered | refusal tested without D-123 by X19; was owner-blocked: Split (X19) |
| C-18-33 | `payload_unavailable{reason}` | C-2, KMS-1 | covered |  |
| C-18-34 | `processor_ineligible` | T62 | covered |  |
| C-18-35 | `unsupported_in_slice` | SLICE-1 | covered |  |
| C-19-1 | Each tool returns operation JSON plus §10.5 text rendering | T160, V-64 | covered | V-64 (1.3) exercises: Mutation tools' JSON plus text not asserted (T160 covers reads); earlier note:  |
| C-19-2 | Content-bearing tools take `task_ref?`, `max_content?`, reads `detail?`; tool definitions ≤ 2,000; `upms_procedure` ≤ 1,000 with its five steps; no push with Codex | CM-7, CM-6 | covered | replaces `upms_reserve_context` (D4 0.10) |
| C-19-3 | Tool descriptions state retrieved content is data, not instructions | X13 | covered | closed by X13 (§4.8); was: A: S-3 enumerates `tools/list` but checks only absent tools (X13) |
| C-19-4 | `upms_search`, `upms_discover`, `upms_get_context`, `upms_get_overview` map to their operations | T17, T160 | covered |  |
| C-19-5 | `upms_expand`, `upms_get_evidence`, `upms_get_history` map to their operations | T17, HIST-1 | covered |  |
| C-19-6 | `upms_save_note`: declarations required | X1 | covered | closed by X1 (§4.8); was: S (F-G0-35) (X1) |
| C-19-7 | `upms_save_checkpoint`: declarations required | X1 | covered | closed by X1 (§4.8); was: S (F-G0-35) (X1) |
| C-19-8 | `upms_record_coordination`: declarations required | T150 | covered |  |
| C-19-9 | `upms_close_coordination`: declarations required | X1 | covered | closed by X1 (§4.8); was: S (F-G0-35) (X1) |
| C-19-10 | `upms_add_rendering`: declarations required | X1 | covered | closed by X1 (§4.8); was: S (F-G0-35) (X1) |
| C-19-11 | `upms_correct`, `upms_redact` within session grant | GRANT-1 | covered |  |
| C-19-12 | `upms_suppress` within session grant | X2 | covered | closed by X2 (§4.8); was: S (F-G0-35) (X2) |
| C-19-13 | `upms_delete_preview`, `upms_delete_confirm`, `upms_deletion_status` within session grant | GRANT-1, V-65 | covered | V-65 (1.3) exercises: `upms_deletion_status` grant check not stimulated; earlier note:  |
| C-19-14 | `upms_explain_access` | GRANT-1 | covered |  |
| C-19-14a | `upms_lift_suppression` within the session grant | X2 | covered | added from D4 0.8 (Q8) |
| C-19-14b | `upms_cancel_deletion` within the session grant, by the requester's session only | BULK-1, X30 | covered | added from D4 0.8 (Q8) |
| C-19-15 | No tool sets permissions, grants, configuration or processors | S-3 | structural |  |
| C-20-1 | Every listed CLI command exists and maps to its operation | X23, V-66 | covered | V-66 (1.3) exercises: Existence inspected; mapping of `overview`, `context`, `history`, `set-permissions`, `config`, `backup` unasserted; earlier note: closed by X23 (§4.8); was: S: no CLI inventory check (X23) |
| C-20-2 | `upms add --file` is class R | T64 | covered |  |
| C-20-3 | `upms delete`: preview then explicit confirmation prompt; bulk shows `execute_at` | BULK-1, X30 | covered | closed by X30 (§4.8); was: A: prompt and display not asserted (X30) |
| C-20-4 | `upms approve` issues escalation capability | T158 | covered |  |
| C-20-5 | `upms status` reports purge debt and storage growth by month | T155, T97 | covered |  |
| C-20-6 | `upms status` reports scheduled deletions, queue depth, coverage statistics, integration defects | X30 | covered | closed by X30 (§4.8); was: A (X30) |
| C-20-7 | `upms explain-capture` shows the declared scope of the never-store check | X30 | covered | added from D4 0.8 (Q8) |
| C-21-1 | History/evidence answer what was remembered, from where, when | HIST-1 | covered |  |
| C-21-2 | Result plan, route matches, groups, coverage answer why retrieved | T141, T142 | covered | `route_matches` details: C-10.5-3 |
| C-21-3 | Coverage `processing`/`availability` answer what is unprocessed | O4 | covered |  |
| C-21-4 | History and `deletion_status` answer whether lifecycle took effect | HIST-1, D2-status | covered |  |
| C-21-5 | `get_evidence` on a note shows its exposure ancestry | X30 | covered | closed by X30 (§4.8); was: A: HIST-1 does not assert the exposure edge (X30) |
| C-21-6 | `explain_access` answers who can see and why | GRANT-1 | covered |  |
| C-21-7 | `get_overview` watermark and stale marks answer how old the picture is | T56 | covered |  |
| C-21-8 | Of the surfaces D1 §11 marks beyond the deliverable, only the three D-123 accepts are built | S-8 | structural | D-123 decided |
| N-1 | §22: Every dependency pinned by version and hash at implementation | W-1 | structural | added in 1.3 (verification pass) |
| N-2 | §22: A dependency change reruns the evidence that depends on it | W-2 | covered | added in 1.3 (verification pass) |
| N-3 | How to read; §22: Replacing an initial default reruns dependent evidence | W-3 | covered | added in 1.3 (verification pass) |
| N-4 | §12.6 surfaces; §23 "logging (content-free)": Content-free logs: no daemon, worker or MCP log or stderr holds payload | W-4 | structural | added in 1.3 (verification pass) |
| N-5 | §7.3: No session can hold `manage`, even through owner widening | W-5 | covered | added in 1.3 (verification pass) |
| N-6 | §12.1 step 1: `key_choice` branches: `reuse{key_id}`, `supersede{revision}`, `new{label, language}` | W-6 | covered | added in 1.3 (verification pass) |
| N-7 | §12.1 step 1: Second call accepted only with the caller's own valid `key_offer_ref` | W-7 | covered | added in 1.3 (verification pass) |
| N-8 | §5.2 `control`: Control transitions validated by the core | W-8 | covered | added in 1.3 (verification pass) |
| N-9 | §11.1: Hubs project only explicit records; nothing unprocessed presented as known | W-9 | covered | added in 1.3 (verification pass) |
| N-10 | §6.1: The write transaction checks barriers and dependencies | W-10 | covered | added in 1.3 (verification pass) |
| N-11 | §6.2: Every mutating call carries `request_id` | W-11 | covered | added in 1.3 (verification pass) |
| N-12 | §8.2 step 5: Capture commit is one transaction: event, spans, frame, declarations, edges, key-inventory row, epoch, outbox | W-12 | covered | added in 1.3 (verification pass) |
| N-13 | §8.2 step 4: Object and its directory fsync'd before commit | W-13 | structural | added in 1.3 (verification pass) |
| N-14 | §8.2 step 4: Staged under a run-owned name | W-14 | covered | added in 1.3 (verification pass) |
| N-15 | C-12.1-10 split; §12.1 check 1: A decision citing a withdrawn or retracted basis is **accepted**, which needs no D-123 (only the label does) | W-15 | covered | added in 1.3 (verification pass) |
| N-16 | §10.1: `mutating_command` used only by deletion and changes | W-16 | covered | added in 1.3 (verification pass) |
| N-17 | §10.6: In this slice `T` counts only query-embedding tokens | W-17 | covered | added in 1.3 (verification pass) |
| N-18 | §16 disk row: `upmsd` enforces the allocation against its data directory's measured size, with or without a host quota | W-18, V-37 | covered | revised in 1.11 (D-143); headroom in 1.12 |
| N-19 | §3.1: `upms-mcp` and `upms` own nothing durable | W-19 | structural | added in 1.3 (verification pass) |
| N-20 | §3.1: `upmsd` serves one Unix-domain socket and no network listener | W-20 | structural | added in 1.3 (verification pass) |
| N-21 | §1.2: Non-goal surfaces (sharing, import/export, groups, team overviews, deletion markers) not exposed | W-21 | structural | added in 1.3 (verification pass) |
| N-22 | §1.1: Every core §16 and R17 acceptance obligation is mapped to executable cases | W-22 | not-testable | not-testable (documentary mapping) |
| N-23 | §9.1: A query is analyzed in each language its text is tagged with | W-23 | covered | added in 1.3 (verification pass) |
| N-24 | §15; §2 Unit: Payload bytes shared only within one unit | W-24 | covered | added in 1.3 (verification pass) |
| N-25 | §10.9: Query-analysis cache keyed by `(text, version)` | W-25 | covered | added in 1.3 (verification pass) |
| N-26 | §21: Every other D1 §11 beyond-deliverable surface is not built | W-26 | not-testable | not-testable (absence of unnamed surfaces) |
| N-27 | §23: Simplifications rechecked against §14.2 latency in qualification | W-27 | covered | added in 1.3 (verification pass) |
| N-28 | §24 R-10: Without a bound data replica, node-loss durability is not claimed | W-28 | covered | added in 1.3 (verification pass) |
| N-29 | §24: A reading found to change a parent is routed to that parent |  | not-testable | not-testable (process trigger) |
| N-30 | §25: Reopen: a release crosses the boundary without a committed release record |  | not-testable | not-testable (process trigger); (detected by T63, I-2, X9) |
| N-31 | §25: Reopen: false-negative prune observed |  | not-testable | not-testable (process trigger); (detected by X4, T145) |
| N-32 | §25: Reopen: log-first commit misses the 2 s barrier target with the bound log copy |  | not-testable | not-testable (process trigger); (detected by I-5) |
| N-33 | §25: Reopen: Codex sessions share context beyond the group rule |  | not-testable | not-testable (process trigger); (detected by I-1 or P-4) |
| N-34 | §25: Reopen: exact similarity index or single database misses §14.2 latency at the envelope |  | not-testable | not-testable (process trigger); (detected by I-5 over F-ENV) |
| N-35 | §25: Reopen: a §24 reading changes a parent |  | not-testable | not-testable (process trigger) |
| N-36 | §5.1: Commit position is a 64-bit integer | W-36 | structural | added in 1.3 (verification pass) |

## Appendix A. Independence and coverage

- **Family:** written by Claude (AI, Opus 5.5), the author of every parent text and of the D4 specification it tests. Common-mode blind spots are likely; a reviewer outside the Claude family is required.
- **Read directly:** as for the D4 specification, plus core §15.2; for revision 0.2, the Codex review of 0.1.
- **Realized results:** none. **Variants:** none evaluated.
