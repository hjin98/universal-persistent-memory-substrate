# UPMS D4 Specification, Change Map (Candidate 0.69 → 0.70)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.70 writes in the owner's decision D-205 (`UPMS_Owner_Decision_Open_Rulings_2026-12-03.md`), by rows of `UPMS_Owner_Questions_25_2026-12-03.md`. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_69.md` | `0b4aa1f07119425b1ea6e6722d93df41a084844bdae70f9252a164ac4b1e06c5` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_70.md` | `afdc8708e41370e589e904dde298bd64267a7bf354125bcb79fac2e404db058a` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| A1 | §14.2, §22 |
| A2 | §5.2, §12.6, §15, R-45. **Simpler than adopted:** the wrapped key is removed instead of kept in a store outside the backups |
| A3 | §14.1, §14.4 |
| A4 | §8.2 step 7, §20 |
| A5 | §10.3 step 6 |
| A6 | §10.4 |
| A7 | §5.1, §10.1, R-42 |
| A8 | §9.2; core candidate 6.31 §7.4 |
| A9 | §10.5 |
| A10 | §12.1; core candidate 6.31 §5.4 |
| A11 | §12.3 |
| B1 | §2, §9.3; annex R6, D2 §2 |
| B2 | §9.3; annex R15 |
| B3 | §10.5; annex R4 |
| B4 | §5.2 |
| B5 | R-24 |
| B6 | Evidence V-12 |
| B7 | §16 |
| B8 | §12.6 |
| B9 | §14.5 |
| B10 | §22 |
| B11 | No text change: §12.6 already lists only restores after which the unit existed; the implementation owes the filter |
| B12 | §16 |
| B13 | §18 |
| B14 | §12.1, §22 |
| B15 | §9.4 |
| B16 | §9.2, R-43 |
| B17 | §9.7 items 2 and 3; bench plan |
| B18, B19 | §10.3 step 6 |
| B20 | §10.3 step 10, R-44 |
| B21 | §10.1 |
| B22 | §5.2 |
| B23 | §10.9 |
| B24, B25, B26, B27 | Evidence X7, V-51, V-64, W-25 |
| B28 | §18 |
| B29 | §14.4 |
| B30 | §12.6 |
| Not in the register | §9.7 item 3: the Markdown dialect, white space after a region, nested list items, closing marks and one-column tables, from the reference chunker's comparison (increment 16c-3). Version 2 is not served. Claude's choice under D-147 |

## Edits

### 0.70.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.69

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.70

````

### 0.70.2 kind: revision 0.70

Was:

````text
It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.71. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_69_Change_History.md`;
````

Now:

````text
Revision 0.69 was ratified with evidence 1.71 (D-203, `UPMS_Owner_Ratification_D4_0_69_Evidence_1_71_Increment_11d_2026-12-03.md`). **Revision 0.70** writes in the open rulings of owner question sets 10 to 16 and of set 25, which the owner adopted as recommended (D-205, `UPMS_Owner_Decision_Open_Rulings_2026-12-03.md`), and clarifies §9.7's chunker. The change map lists each row of the register with its place. It is bound with core candidate 6.31, retrieval annex candidate 6.31, D2 candidate 1.15 and evidence candidate 1.72. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_70_Change_History.md`;
````

### 0.70.3 date

Was:

````text
**Date:** 30 November 2026

````

Now:

````text
**Date:** 3 December 2026

````

### 0.70.4 author: revision 0.70

Was:

````text
(30 November 2026), recorded as D-202. No subagents
````

Now:

````text
(30 November 2026), recorded as D-202; revision 0.70 after the owner's answer "Adopt as recommended" (3 December 2026), recorded as D-205. No subagents
````

### 0.70.5 parents: revision 0.70

Was:

````text
**For revision 0.54:** D2 candidate 1.14 in place of 1.13.

````

Now:

````text
**For revision 0.54:** D2 candidate 1.14 in place of 1.13. **For revision 0.70:** D-205, core candidate 6.31 with retrieval annex candidate 6.31, and D2 candidate 1.15; this revision is conditional on their ratification.

````

### 0.70.6 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_71.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_72.md` (the acceptance evidence)
````

### 0.70.7 §2 delta (B1)

Was:

````text
| **Delta** | The spans committed after the newest published watermark, scanned exactly by every plan (R6 item 3) |
````

Now:

````text
| **Delta** | The eligible spans that no published segment of the plan's own version covers, whatever their commit position; every plan scans them exactly or reports them unevaluated (R6 item 3, §9.3) |
````

### 0.70.8 §5.1 times (A7)

Was:

````text
- Valid time, stated occurrence time and observed time are stored separately from commit time (core §5.6), each with a precision field (`exact`, `day`, `interval`, `unknown`).
````

Now:

````text
- Observed time is stored separately from commit time (core §5.6), with a precision field (`exact`, `day`, `interval`, `unknown`). No record kind of this slice states a valid time or an occurrence time, so none is stored, filtered on or derived here; they arrive with the kinds that state them (D-205 A7, reading R-42).
````

### 0.70.9 §5.2 release spans (B22)

Was:

````text
`released_revisions[]`, `released_hub_lines[]`, `committed_at` | Committed before the response leaves `upmsd` (core §8.2) |
````

Now:

````text
`released_revisions[]`, `released_spans[]` (revision and byte range, for each item released in part), `released_hub_lines[]`, `committed_at` | Committed before the response leaves `upmsd` (core §8.2), and immutable after |
````

### 0.70.10 §5.2 key inventory (A2)

Was:

````text
`wrapped_key`, `scope_key_ref`, `copies[]`
````

Now:

````text
`wrapped_key` (absent once the version is `destroy_pending` and its unit's live surfaces are purged, §15), `scope_key_ref`, `copies[]`
````

### 0.70.11 §5.2 key inventory constraint (A2)

Was:

````text
no key destroyed while it protects a surviving unit, segment or hub line, or while a backup holding what it protects survives (R11) |
````

Now:

````text
no key is recorded `destroyed` while it protects a surviving unit, segment or hub line, or while a backup holding what it protects survives (R11) |
````

### 0.70.12 §5.2 segment tiers (B4)

Was:

````text
| `tier` (`E1`, `A`), `analyzer_version` or `embedding_version`, `covered_watermark`,
````

Now:

````text
| `tier` (`E1`, `E2`, `A`), `analyzer_version`, `extractor_version` or `embedding_version`, `covered_watermark`,
````

### 0.70.13 §8.2 start-up recovery (A4)

Was:

````text
the rename is completed; otherwise the payload is fetched from the mirror or the newest backup that holds it; otherwise the event reads `payload_unavailable` and is listed for repair, never invented (core §9.2).
````

Now:

````text
the rename is completed; otherwise the payload is fetched from the mirror while the online replica is enabled; otherwise the event reads `payload_unavailable` and is listed for repair, never invented (core §9.2). Archives are encrypted to the owner's recovery key (§14.5), so start-up reads none. The owner repairs listed payloads with the kit: `upms restore repair-payloads --archive <path | remote:path> --recovery-key <file> --kit <file>` verifies the archive as §14.4 step 1 does, and puts back only payloads that are listed as unavailable, whose digests match their records and whose units have no tombstone. It changes no record, control or credential, and is logged without content (D-205 A4).
````

### 0.70.14 §9.2 processing: request content and tags (B16, A8)

Was:

````text
a crash leaves the attempt `uncertain` and a retry is a new attempt.

````

Now:

````text
a crash leaves the attempt `uncertain` and a retry is a new attempt.

**Request content.** A caller's query text, or a label it offers before anything is committed, may be embedded for that request without a processing record or manifest. The input and its vector are not retained after the request, and what the request returns is released or withheld under the ordinary rules (D-205 B16, reading R-43).

**Restriction tags and processors.** No rule of this slice lets a processor satisfy a restriction tag, so language identification, embedding and every other model-based job exclude a tagged record. The exclusion is listed in the job's manifest, and the record counts as unprocessed, only to readers who may know that it exists (D-205 A8).
**Restriction tags and index entries.** Each index entry carries its own inputs' tags, and a segment may hold entries that a given reader cannot read: eligibility filters each entry on every path (R5, §7.1). So a tagged record changes no other reader's results, coverage or absence statement (core candidate 6.31 §7.4; D-205 A8).

````

### 0.70.15 §9.3 delta and cadence (B1, B2)

Was:

````text
- The **delta** is every span with commit position above the lowest covered watermark of the published set that the plan uses. Every plan scans the delta exactly with the same analyzer, or reports it as unevaluated (R6 item 3). The indexer publishes before the delta exceeds 10,000 spans or 60 s (R15).
````

Now:

````text
- The **delta** is every eligible span that no used, published segment of the plan's own version covers: normally the newest spans, and also any gap among older ones. Every plan scans the delta exactly with the same analyzer, or reports it as unevaluated (R6 item 3). Within the bound workload (profile §3.7) and with the KMS available, the indexer publishes before the delta exceeds 10,000 spans or 60 s (R15). Under overload or an outage it reports the delta's size and age instead, and exactness is unaffected.
````

### 0.70.16 §9.4 long rendered text (B15)

Was:

````text
is also embedded. A similarity hit through that vector
````

Now:

````text
is also embedded. Rendered text longer than the version's chunk maximum is cut into windows as a too-long sentence is (§9.7 item 3), one vector each. A similarity hit through any of these vectors
````

### 0.70.17 §9.7 version 1 overlap (B17)

Was:

````text
| Chunker | Windows of at most 256 tokens overlapping by 32, within one span | Chunker 2 (item 3) |
````

Now:

````text
| Chunker | Windows of at most 256 tokens, within one span, overlapping by the fewest whole characters that cover at least 32 tokens | Chunker 2 (item 3) |
````

### 0.70.18 §9.7 regions: the Markdown dialect and fences

Was:

````text
and every fenced code block, which is a region of its own. Text before the first heading line is a region.
````

Now:

````text
and every fenced code block, which is a region of its own. Text before the first heading line is a region. Markdown structure is read by CommonMark 0.31.2, with the tables of GitHub Flavored Markdown 0.29: a fenced code block inside a list item or quotation is a fenced code block too, and a heading may be underlined. Text of white space only that follows a region belongs to that region and never forms one.
````

### 0.70.19 §9.7 units: nested items and closing marks

Was:

````text
lines inside a code block, a table, or text with no sentence boundary.
````

Now:

````text
lines inside a code block, a table (a one-column table included), or text with no sentence boundary. A list item includes the items nested in it; one that does not fit is split into its own text and its nested items. Closing quotation marks and brackets after a sentence's last mark stay with the sentence.
````

### 0.70.20 §9.7 overlap (B17)

Was:

````text
a single sentence or line above the maximum is cut into 256-token windows overlapping by 32 tokens, the only overlap.
````

Now:

````text
a single sentence or line above the maximum is cut into windows of at most 256 tokens overlapping by the fewest whole characters that cover at least 32 tokens, the only overlap. No cut falls inside a character.
````

### 0.70.21 §10.1 mutating_command (B21)

Was:

````text
`mutating_command` is used only by deletion and other changes (§12.6).
````

Now:

````text
`mutating_command` is used only by deletion and other changes (§12.6); a search that asks for it is refused with `plan_invalid{reason: consequence_class}`.
````

### 0.70.22 §10.1 valid-time filter (A7, B21)

Was:

````text
- `filters`: time range (commit or valid time), record kinds,
````

Now:

````text
- `filters`: commit-time range (any other time axis is refused with `plan_invalid{reason: valid_time_unavailable}`, §5.1), record kinds,
````

### 0.70.23 §10.3 ordering version 1 (A5, B18, B19)

Was:

````text
**Version 1**, served by configuration 1, is the D2 §6 baseline (core §10.2: time and task scope, explicit priority, freshness and open obligations, then lexical rank by BM25 over segment statistics for exact routes and similarity rank for proposals).
````

Now:

````text
**Version 1**, served by configuration 1, is the D2 §6 baseline (core §10.2), by these keys in turn:
   1. a record associated with the request's `task_ref`, by its context frame or its checkpoint, before any other; all records tie here when the request carries none (D-205 A5);
   2. the caller's home scope before any other scope;
   3. explicit priority, which no record of this slice carries, so all tie;
   4. open coordination records, then other current records, then closed or superseded coordination records;
   5. lexical rank for exact routes, by BM25, and similarity rank for proposals;
   6. the newest commit, then the revision identity.

   BM25's document frequencies and lengths are counted over the caller's eligible spans only, so a record the caller cannot read changes no order (R5; D-205 B18). Under a candidate cap, ordering applies within each window (step 9).
````

### 0.70.24 §10.3 matching rules (B20)

Was:

````text

### 10.4 Absence (Contract)

````

Now:

````text
10. **Matching** (D-205 B20, reading R-44).
   - The words of `query_text`, and of each alternative, must all occur in one span. Words spread over several spans of a record do not match it.
   - Coordination records are matched on their text in the canonical tables, without BM25 or similarity. Structural atoms do not reach them, so a plan with a structural atom never states absence over them.
   - The extraction index's delta is not evaluated at query time, so a structural route over spans not yet extracted states no absence.
   - Until a plan family has a fitted predictor (§10.6), its plans run under their caps and the answer says that no time estimate exists yet.

### 10.4 Absence (Contract)

````

### 0.70.25 §10.4 absence (A6)

Was:

````text
no cap reached and no tier unavailable (RT4, T143).
````

Now:

````text
no cap reached and no tier unavailable (RT4, T143). The tiers are the exact ones and the similarity tier: a query that could not be embedded withholds the statement. Spans not yet embedded do not make the similarity tier unavailable; the answer names them in `processing.unprocessed` beside the statement (D-205 A6).
````

### 0.70.26 §10.5 via (B3)

Was:

````text
- `items[].via`: `original`, `extraction` (an E2 rule match) or `rendering_insertion`;
````

Now:

````text
- `items[].via`: `original`, `extraction` (an E2 rule match), `declaration` (a declared index term or referent), `tag` (a restriction tag) or `rendering_insertion`;
````

### 0.70.27 §10.5 objection coverage (A9)

Was:

````text
`scope_note` is always `"results cover only records you may read"`;
````

Now:

````text
`scope_note` is always `"results cover only records you may read"`. `objection_coverage` is `null`, and no text states objection coverage, since this slice has no objections (D-205 A9, §21);
````

### 0.70.28 §10.9 continuations (B23)

Was:

````text
they expire after 1 h and are revalidated against current eligibility on use (core §10.1).
````

Now:

````text
they expire after 1 h and are revalidated against current eligibility on use (core §10.1). An item that became unreadable is never shown: the page omits it, or, where the page can no longer reproduce its window (§10.3 step 7), it is refused and the read starts again (D-205 B23).
````

### 0.70.29 §12.1 similarity threshold (B14)

Was:

````text
or label-embedding similarity ≥ 0.85 (**initial default**), across languages.
````

Now:

````text
or label-embedding similarity ≥ 0.85 (**initial default**, provisional until development calibration, §22), across languages.
````

### 0.70.30 §12.1 hidden keys (A10)

Was:

````text
it is never a conflict.
3. **Decisions**
````

Now:

````text
it is never a conflict. An identifier is unique within its scope whoever can read it (§5.2), so refusing a duplicate can tell a holder of `write` that a key it cannot read exists. This slice accepts that: the refusal discloses the equality and nothing else of the hidden key, and a deleted key's identifier stops being comparable when the key is purged (core candidate 6.31 §5.4; D-205 A10).
3. **Decisions**
````

### 0.70.31 §12.3 the operation (A11)

Was:

````text
`correct{target_revision, replacement? | retraction: true, request_id}`:
````

Now:

````text
`correct{target_revision, replacement? | retraction: true | language_tag: {span, tag}, request_id}`:
````

### 0.70.32 §12.3 language tag correction (A11)

Was:

````text
- On an event: a replacement creates a new event revision with `prior_revision`; a retraction creates a retraction control. On a coordination record: a new revision superseding it.
````

Now:

````text
- On an event: a replacement creates a new event revision with `prior_revision`; a retraction creates a retraction control. On a coordination record: a new revision superseding it.
- **A language tag** (core §5.9; D-205 A11): `language_tag` names one span of an event revision and a BCP 47 tag. The text, its revision and its citations stay as they are. The correction is a control that replaces the span's detected tag, with the corrector as its source in place of a detection confidence, and history shows both. The span's postings and extracted entries under the old tag are rejected by the barrier below, and the span is analyzed again under the new tag. Detection never replaces a corrected tag.
````

### 0.70.33 §12.6 what a confirmation binds (B8)

Was:

````text
If the target set, any effect or the authorization differs, it is refused with `preview_changed` and a fresh preview, paginated under §10.10
````

Now:

````text
If the target set, any effect or the authorization differs, it is refused with `preview_changed` and a fresh preview. The effects are those the preview can show the caller: a dependent the caller cannot read survives the deletion, is never acted on and does not refuse a confirmation. **Stated limit:** a rendering of the target holds the target's own bytes and is purged with it even where the caller cannot read it, so its appearance can refuse a confirmation (D-205 B8). The fresh preview is paginated under §10.10
````

### 0.70.34 §12.6 cancel from another session (B30)

Was:

````text
moves it to `cancelled` before `execute_at`; a cancelled deletion never executes.
````

Now:

````text
moves it to `cancelled` before `execute_at`; a cancelled deletion never executes. Any other session's call gets `not_found_or_unauthorized`, as for a deletion that does not exist.
````

### 0.70.35 §12.6 archive copies (A2)

Was:

````text
**archive copies**: every `backup_inventory` archive row whose cut lies after the unit's creation, with its state and how it leaves (§14.5);
````

Now:

````text
**archive copies**: every `backup_inventory` archive row whose cut lies after the unit's creation and before its payload and its wrapped key left the live stores (§15), with its state and how it leaves (§14.5). A later archive holds neither, so it is not a copy;
````

### 0.70.36 §14.1 redaction replay (A3)

Was:

````text
| `redaction` | Original revision identity, replacement revision identity, removed byte ranges as offsets only |
````

Now:

````text
| `redaction` | Original revision identity, replacement revision identity, removed byte ranges as offsets only. The replacement's bytes are never rebuilt from the original: where no copy of the replacement survives, §14.4 lists it as missing (D-205 A3) |
````

### 0.70.37 §14.2 parts of a large entry (A1)

Was:

````text
An operation entry is **resolved** when a decision entry for it is durable in every enabled copy:
````

Now:

````text
**Large entries** (D-205 A1). A log record holds at most 1 MiB (**initial default**). An operation entry whose replayable state is larger is written as **parts** followed by the entry. A part is a third sort of log record: it carries the operation's identity, its own number and a piece of the replayable state. It is authenticated and appended like any record, and it decides nothing and has no effect by itself. The operation entry names the positions of its parts, their count and the digest of the whole state, and is appended only after every part is durable in every enabled copy.
- **One operation.** The entry is validated, decided, committed and replayed as one, however many parts it has. Its barrier takes effect for every target or for none.
- **A crash** before the entry is appended leaves parts that no entry names. They are ignored at start-up and on restore, and the caller's retry writes new ones.
- **A prefix** of the log that holds the entry holds its parts, since they precede it. An entry with a missing or unauthentic part is itself unauthentic (below, and §14.4 step 3).
- Records of other operations may lie between the parts.

An operation entry is **resolved** when a decision entry for it is durable in every enabled copy:
````

### 0.70.38 §14.2 sorts of entries (A1)

Was:

````text
The recovery log holds two sorts of entries: **operation entries**
````

Now:

````text
The recovery log holds two sorts of entries, and the parts of large ones (below): **operation entries**
````

### 0.70.39 §14.4 an unauthentic entry (B29)

Was:

````text
An entry that cannot be verified or applied keeps its scope closed.
````

Now:

````text
An entry that authenticates but cannot be applied keeps its scope closed. An entry that does not authenticate cannot name its scope reliably, so unless it is a torn tail that §14.2 discards or replaces, the restore is refused and nothing is served from it (D-205 B29).
````

### 0.70.40 §14.4 a cut before a redaction (A3)

Was:

````text
every projection that would render it says "⟨kind⟩ missing since restore ⟨id⟩" (core §12.4, restore closure).
````

Now:

````text
every projection that would render it says "⟨kind⟩ missing since restore ⟨id⟩" (core §12.4, restore closure). A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged before serving, and the replacement is listed as missing, so removed text never returns and the retained text is stated as lost (D-205 A3).
````

### 0.70.41 §14.5 disabling during an outage (B9)

Was:

````text
Disabling the replica is accepted during an outage. Its `backup_config` entry
````

Now:

````text
Disabling the replica is accepted during an outage, when the local log is complete, with no missing or torn tail; reconciliation with the unreachable log copy is not needed. Otherwise the instance stays closed until the log copy returns or a §14.4 restore. A restored instance still waiting for its continuity attestation admits no disable and waits for the log copy (D-205 B9). The disable's `backup_config` entry
````

### 0.70.42 §15 destruction (A2)

Was:

````text
- On purge the unit's key moves to `destroy_pending` and is destroyed when the last backup holding it rotates.
````

Now:

````text
- On purge the unit's key moves to `destroy_pending`. Nothing reads a purged unit, and each earlier backup carries its own wrapped copy of the key with what it protects. So once every live surface of the unit is purged (§12.6), the wrapped key is removed from the live store, and the inventory row keeps the key's identity, its state and its listed copies. Archives built after that carry no copy of it. The key is recorded `destroyed` when the last listed copy leaves, so a deletion can complete while archives continue (D-205 A2, reading R-45). A physical backup (§14.3) can hold removed rows in its pages and log segments. Before each base backup the table that held the wrapped keys is therefore rewritten, and a base backup or log segment begun before that rewrite counts as a copy until it rotates.
````

### 0.70.43 §16 quota (B7)

Was:

````text
| Scope quota | `quota_exceeded` before acknowledgement; never accept and drop (core §8.6) |
````

Now:

````text
| Scope quota | `quota_exceeded` before acknowledgement; never accept and drop (core §8.6). A barrier (a correction's or redaction's withholding, a retraction, a suppression, a deletion) proceeds at quota. Text a correction adds in its replacement counts against the quota |
````

### 0.70.44 §16 the age sweep's share (B12)

Was:

````text
At least 20% of processing capacity sweeps unprocessed spans by age (R15).
````

Now:

````text
At least 20% of processing capacity sweeps unprocessed spans by age (R15), counted in worker-seconds over each 10-minute window, with a job's time divided between the windows it spans. Time in which purge holds the scope is left out of the capacity, and time a sweep job waits for a lock does not count as sweeping (D-205 B12).
````

### 0.70.45 §18 processing_deferred (B13)

Was:

````text
| `payload_unavailable{reason}` | §8.2, §15 |
````

Now:

````text
| `payload_unavailable{reason}` | §8.2, §15 |
| `processing_deferred` | `upms rebuild` or another nonessential job asked for while the processing queue is saturated (§16); nothing was started |
````

### 0.70.46 §18 processor_ineligible (B28)

Was:

````text
| `processor_ineligible` | A request would send content to an unbound processor, for example a translation request (core §7.4, T62) |
````

Now:

````text
| `processor_ineligible` | A request would send content to an unbound processor (core §7.4). No operation of this slice requests a translation, so such a request is `unsupported_in_slice` (T62) |
````

### 0.70.47 §20 the payload repair (A4)

Was:

````text
`attest-continuity`, `resolve --set-aside | --reissue`, `review`)
````

Now:

````text
`attest-continuity`, `resolve --set-aside | --reissue`, `review`, `repair-payloads`, §8.2)
````

### 0.70.48 §22 defaults (A1, B10, B14)

Was:

````text
| KMS without the online replica | The local key store of profile §3.6 | §15 |
````

Now:

````text
| KMS without the online replica | The local key store of profile §3.6 | §15 |
| Scope-key rotation | Every 365 days | §15 |
| Recovery-log record | At most 1 MiB; a larger operation entry is written in parts | §14.2 |
| Similar-key threshold | Label-embedding similarity 0.85, provisional: with the pinned model an unrelated pair scored 0.860. Development calibration (evidence §6.2) proposes its replacement on labeled pairs with fresh confirmation data | §12.1 |
````

### 0.70.49 R-24 (B5)

Was:

````text
| R-24 | E1 under analyzer version 1, rule-based E2 and hub projections invoke no processor and rebuild under containment; A waits for review |
````

Now:

````text
| R-24 | E1 under analyzer version 1, rule-based E2 and hub projections invoke no processor **that needs an eligibility binding or a restore review**, and rebuild under containment; A waits for review. Rule extraction is still recorded as processing (§9.2; D-205 B5) |
````

### 0.70.50 new readings R-42 to R-45

Was:

````text
| R-39 | `discover` carries no query text,
````

Now:

````text
| R-45 | A purged unit's wrapped key leaves the live store once the unit's live surfaces are purged; its row stays `destroy_pending` until the last listed copy leaves | D-205 A2 adopted a separate store, outside every backup, for keys awaiting destruction. Nothing reads such a key, and a backup that holds the unit's payload holds its key too, so no store is needed to the same effect (SC-I14AR-C01, SC-I15B-01) | A use of a purged unit's key by the live instance |
| R-44 | Matching is per span; coordination records are matched canonically; a cold plan family gives no time estimate | Readings I-202, I-204, I-205 and I-208 of increment 11a, adopted by D-205 B20. The retrieval bench measures a disjunctive alternative for multi-word queries before adoption | A bench result against per-span matching |
| R-43 | Core §8.4's committed manifest covers processing of stored content; a request's own text may be embedded for that request alone | SC-I10B-02, D-205 B16: a label offered before commit, and a query, are no revision that a manifest could name | A request text that is retained |
| R-42 | Core §5.6's separation of valid, occurrence and observed time binds a kind that states them; this slice's kinds state only observed time | SC-I11A-03, D-205 A7 | A kind that states a valid or occurrence time |
| R-39 | `discover` carries no query text,
````
