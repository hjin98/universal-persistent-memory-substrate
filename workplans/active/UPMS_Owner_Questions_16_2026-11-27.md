# UPMS Owner Questions, Set 16: Increment 11a, `search` (27 November 2026)

27 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions, not decisions

This set follows set 15. Increment 11a builds `search` (D4 §§10.1–10.5). Claude wrote it under the arrangement that Claude implements until 28 November. Astra (Codex) reviewed the first build; nine Claude review rounds followed while the Codex account's usage refreshed.

**Status (27 November 2026).**

| Item | State |
| --- | --- |
| Branch | `upms-increment-11a` at `acce18d` (worktree `.dev/wt11a`; not merged) |
| Astra, first review | NO-PASS: F-I11A-01 to -11 and SC-I11A-01 to -03 (`UPMS_Slice_1a_Core_Increment_11a_Astra_Review.md`) |
| Claude review rounds one to nine | Rounds one to eight NO-PASS, each repaired; round nine PASS conditional on the runs below (`..._Repairs_9_Claude_Review.md`). **Not independent.** |
| Whole suite at `d0a94fe` (code identical at `acce18d`) | 944 tests OK |
| `c11a` mutants at `d0a94fe` | 57 of 58 killed by their intended tests; the survivor is removed as equivalent, with the reason in `tests/README.md` |
| Next | One independent Astra pass after the Codex refresh; no PASS of record before it |


Ten readings were needed where accepted authority leaves a choice or reads ambiguously. Each is implemented as stated, recorded as I-200 to I-209 in `src/upms/README.md`, and proposed here for a D4 0.52 note or a ruling. None is ratified by implementation or review.

## 1. BM25 over the readable population (I-200)

**The text.** D4 §10.3 item 6 orders exact items by "BM25 over segment statistics".

**The problem.** Read literally, document frequencies and lengths would include records the caller may not read. Text corrected away but still in a segment's postings is one example. Such records would then change how readable records are ordered. Annex R5 requires eligibility on every path, ordering included.

**What the implementation does.** It counts BM25's inputs only over the caller's eligible spans, and each query word counts once, by its best-scoring form (a word and its stem are one unit):
- from segment postings, where a segment of the current analyzer version covers the span;
- from canonical text otherwise.

Document length is the span's UTF-8 bytes, with `k1 = 1.2` and `b = 0.75`.

**Recommendation:** state in D4 0.52 that ranking statistics are computed over the caller's population. Leave the parameters to the bench.

## 2. Ordering version 1's keys (I-201)

**The text.** D2 §6 item 2 orders by time and task scope, explicit priority, freshness and open obligations, then lexical rank.

**The problem.** This slice has no priority field and no task-scope field on records, and V-32's fixture is "unspecified".

**What the implementation does.** Version 1 orders by:
1. the caller's home scope first;
2. a constant priority;
3. open coordination records, then other current records, then closed or superseded coordination records;
4. BM25;
5. newest commit;
6. revision ID.

"Freshness" is read as current versus superseded, not raw recency, so lexical rank still orders.

**Recommendation:** confirm or replace these keys in D4 0.52, and give V-32 its fixture in evidence 1.54.

## 3. Multi-word queries (I-202)

**What the implementation does.** A query's words must all occur in one span, the citation unit. Each alternative compiles the same way, and an item ranks by its best-matching phrasing.

**Why.** It makes the absence sentence meaningful for a multi-word query.

**The cost.** A record whose words fall in different spans, for example two sentences, does not match.

**Recommendation:** accept this for the slice, and have the bench (increment 17) measure a disjunctive alternative before adoption at 18.

## 4. Query runs under every analyzer (I-203)

Compiling every query under all analyzers closes the I-95 limit (F-I9CR-01) before absence is released to an agent. No decision is needed unless you disagree.

## 5. Caps, cold start and totals (I-204, I-205)

**What the implementation does:**
- **Cold start.** Until calibration there is no time predictor. Plans run under their caps, and the answer says "no time estimate yet for this kind of plan".
- **Caps.** A cap gives a `lower_bound` total with its own event.
- **Unevaluated parts.** A part left unevaluated without a cap gives `unknown`.
- **Absence.** "No tier unavailable" in the absence rule is read as the exact tiers. Similarity never supports absence.
- **Structural routes.** The rule-extraction delta is never evaluated at query time, so a structural route over new, unindexed records never states absence.

**Recommendation:** record these in D4 0.52.

## 6. Two refusals (I-206)

- **`mutating_command`.** A search with `consequence_class: mutating_command` is refused (W-16 says only "refused").
- **Valid-time filters.** These are refused because no record carries valid time in this slice.

**Recommendation:** name the refusal codes in D4 0.52 §18.

## 7. A test change to know about

The binding 2,000-token limit on tool definitions (CM-7) is now checked with the pinned tokenizer. It had silently been skipped in Claude's runs since the download, because a test variable was unset. The tools measure 1,772 tokens under configuration 1 and 1,798 under configuration 2.

The tests' rough stand-in counter overcounts this text by about a fifth, so its proxy bound was raised to 2,400 with the reason recorded. No decision is needed unless you disagree.

## 8. Three serious challenges from Astra's first review

Astra (Codex, independent) raised three SERIOUS CHALLENGEs in the first review of 11a. Each is the owner's to rule on; the implementation keeps the safe reading until then.

**SC-I11A-01, baseline ordering (D2 §6, core §10.2, D4 §10.3).** I-201's keys are not shown to realize D2's named dimensions, and D4 §5.2's `task_ref` gives a task association the keys ignore. Example: two readable records share scope and status; one belongs to the requested task, the other matches more often. I-201 lets the second lead; a task-first ordering would not.
- **Question:** bind the dimensions, their precedence and absent values (D2/D3), and give V-32 adjacent-pair fixtures (evidence).
- **Recommendation:** task association first when the request carries `task_ref`, then I-201's keys; V-32 fixtures from that.

**SC-I11A-02, the absence precondition (D4 §10.4).** D4 asks for "no tier unavailable". I-205 read that as the exact tiers. The implementation now applies the stronger reading: absence also needs similarity evaluated, so an unavailable query embedding withholds it. A related point (N-6): eligible spans the A tier has not yet embedded do not stop similarity counting as evaluated.
- **Question:** which tiers does "no tier unavailable" quantify over, and does an unembedded A delta count as unavailable?
- **Recommendation:** keep the strong reading for the slice; treat the A delta as not unavailable, but name it in coverage.

**SC-I11A-03, the valid-time filter (D4 §§5.2, 10.1).** D4 advertises filtering on valid time, but no field of this slice carries it. The implementation refuses every valid-time filter (I-206).
- **Question:** define the axis for this slice, or remove it from the slice's interface.
- **Recommendation:** remove it for Slice 1a and name the refusal in D4 0.52 §18.

## 9. Candidate windows and their limits (I-207)

**The text.** D4 §16: "Candidate generation stops; the total is a lower bound; coverage records the event `candidate_cap` with a continuation."

**What the implementation does.**
- Candidates are keyed by commit position across every scope; a rendering takes its source's key.
- Generation runs after the continuation's cursor in blocks that grow from about 256 items, doubling up to 20,000, and never split a source from its renderings.
- Generation stops after the block that brings the candidates to the 200-candidate cap; the window keeps the first 200 by key, and its continuation resumes after them.
- A work-budget stop ends the window before the first key the stop left undecided, and the continuation resumes there.
- Ordering applies within a window, so an item of a later window can outrank one of an earlier window.
- A part an earlier window left unevaluated keeps the final total `unknown`.

**A question for you and D3 (Claude's fifth and sixth review rounds).** Core §9.5 promises "explicit partial coverage and a continuation token" when a bounded scan cannot cover its gap, and D4 §16 pairs `candidate_cap` with a continuation. One case cannot meet both: the window's fixed work (fixing eligibility, the coordination population, identifiers) or the evaluation of its first block uses up the engine cap. Then nothing can be kept in key order (with one member and one scope, a stop late in the first block may still keep its earlier groups). The implementation keeps what it found up to the cap, names what it trimmed, reports `budget_limited` and offers no window continuation, because a token at the same cursor would only repeat. Page continuations of its own items still run; each re-runs the window, and one that stops differently is refused as `search_projection_changed`. Each block repeats fixed work (a connection, a key check, a segment decode), so how often this happens under the 0.2 s and 1 s caps is unmeasured.
- **Question:** is that an acceptable reading for the slice, or should the slice issue a token anyway, or raise the cap for a window's first block?
- **Recommendation:** accept the reading for the slice, measure the frequency and the per-block cost at the bench, and have `next_calls[]` offer a narrower plan or escalation (11b, §10.6).

**Stated limits** (Claude's review rounds three to six; proposed, not ratified):
- each block repeats every member's fixed work, so a window over N items costs about log2(N / 256) + 1 times that work up to about 32,500 items, and once more per 20,000 items beyond (R3-4, R6-3);
- within an evaluation the budget stopped, spans undecided for another reason also hold the window back, which only slows progress (R5-2);
- a pruning incident makes the segments pruned earlier in the same evaluation undecided until rescanned (R5-3);
- a pruning incident found in a later block does not rescan segments pruned by earlier blocks; the answer reports `pruning_disabled` (R3-5);
- the key sort and each evaluation's connection run before their first checkpoint (R3-8);
- a record that becomes readable between windows, keyed below the cursor, is not answered in that chain; a rendering whose source changes eligibility between windows can be released twice or skipped (R3-10, R4-4);
- a final total stays `unknown` after a transient failure that a later window repaired (R4-7);
- a single source with more than 200 matching renderings is cut inside, and its later renderings are decided without it (R5-5).

**Recommendation:** state in D4 0.52 that ordering is per window under a cap, and record these limits.

## 10. Coordination records in search (I-208)

Coordination records are matched on their text, canonically, without an index, BM25 or similarity. Structural atoms do not reach them, so a structural query never states absence over them.

**Recommendation:** record this in D4 0.52 §10.3.

## 11. Tagged records and the E2 index (I-104, Claude's eighth review round)

**The texts.** Core §7.4: a representation UPMS derives carries the union of its inputs' restriction tags, and a reader must satisfy them all. D1 F-46 item 2 and annex T148: coverage speaks only of records the reader may know exist, and a reader gets the same coverage as if no hidden record existed.

**The problem.** In 10a, one E2 segment indexes every record in its range. With the tag registry empty, no reader satisfies any tag, so one tagged record made its whole segment unavailable to everyone (I-104, accepted by Astra as an availability limit). In 11a that became a disclosure: a reader's `search` reported the segment as unevaluated, with an `unknown` total and no absence, only because a hidden record was there.

**What the implementation does now.** E2 builds leave out every record whose tags no reader can satisfy and list them in the build's manifest. The segment's tag union then holds no such tag, and no reader's answer shows anything of the hidden record. The A tier already works this way.

**Two readings of core §7.4, for D3** (Claude's ninth review round, R9-2). Core §7.4 lists "an index entry" among the derived representations that carry their inputs' tags, and annex R5 lets shared internal structures hold content a reader may not see, provided it cannot affect what the reader is shown.
- **Per entry:** each index entry carries its record's tags, and a segment may hold hidden records because each reader's results are filtered by eligibility. This meets core §7.4, F-46 and T148 together, realizes evidence V-31's E2 branch as written, and needs neither the exclusion nor E2's segment-wide check. E1 already works this way, and so does a record tagged after a build.
- **Per segment:** a segment carries its inputs' tag union and every reader must satisfy it all. This needs the exclusion, leaves V-31's E2 branch realized only under a test binding (as for E5, SC-I10B-04), and needs an E2 rebuild whenever a tag is added. If D3 holds this reading, V-31 and T148 conflict while the registry is empty, which is a SERIOUS CHALLENGE to D3 and the evidence owner.
- **Question:** which reading does core §7.4 intend?
- **Recommendation:** the per-entry reading. Then remove the E2 exclusion and the segment-wide check in a follow-up; until you rule, the exclusion stays, because it is safe under either reading.

**Stated limits until then:** a caller-less (internal or test) evaluation counts an excluded record as an evaluated non-match; a later tag registry that makes an excluded record readable needs an E2 rebuild that nothing forces yet.

## 12. What is left to 11b or later (I-209)

TOPK-1's 50-chunk count, PG-1's content cut over proposals, T165, T148/T167, DENY-1 over search, X24's full schema check and P-RES's declared-referent branch are not yet realized. The label index keeps embedding version 1.

No decision is needed now; they are listed so the 11b review can check them.

