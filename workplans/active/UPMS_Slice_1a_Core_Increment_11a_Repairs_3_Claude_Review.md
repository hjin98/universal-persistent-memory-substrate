# UPMS Slice 1a-core Increment 11a Repairs Review, Round Three (Claude, not independent)

## 1. Reviewer, harness and date

- **Reviewer:** Claude (Anthropic), Opus 5.5 (`claude-opus-5-5`). The author of the redesign is also Claude, so under AGENTS.md this review is **not independent**. It cannot stand in for the Codex (Astra) pass that has to come before any PASS of record.
- **Harness:** Claude Code subagent, read-only shell inspection (`git diff/show/log`, `grep`, `sed -n`, `sha256sum`).
- **Date:** 27 November 2026.
- **Subject:** `596a818..94b567a` on branch `upms-increment-11a`, worktree `.dev/wt11a`. HEAD is `94b567a64b05017ee8644b546ca68bd1d6fd5637` and the worktree is clean (`git status --short` is empty).
- **What I did and did not do:** I created, modified, renamed or deleted no file other than this record. I ran no test, mutant, database or server. Every counterexample below is a static execution trace through the code at `94b567a`; none was observed in a run.
- **Anchoring:** I read the request and the round-two Claude review (N-1 to N-10), so I am anchored on their framing. I rebuilt the contract from D4 0.51 §10 and §16, core 6.29 §10, annex 6.28 R4 and R5, and D2 1.11 §6 and §7, then traced the code against that contract rather than against the commit message.

## 2. Files read and their SHA-256

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_3.md` | `886457ced05b91d78efe861c01d6f64b829e25642ca97b07a15787599099bc0e` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Claude_Review.md` | `dab0a0bbf5cf7d5c5033596f1a48b9e90d954ba0056cb913f9ff7e7b11d20d16` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` (§9.4, §10, §16) | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` (§9 overlay line, §10.1) | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` (R4, R5) | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` (§6, §7) | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `.dev/wt11a/src/upms/search.py` | `3d60e2e196f9422c7377ab07820baadf9d08ad155b9bded96a32099cd938f307` |
| `.dev/wt11a/src/upms/index.py` | `cd4218111a9c36e0c5dcf8d2575b1fc7948cebd5bfedd1fb40578eadddfe3869` |
| `.dev/wt11a/src/upms/e2.py` | `58428b18dd9d259b0e62f57b16fb1789a0ed86b39175b8a6494db067d94cd960` |
| `.dev/wt11a/src/upms/lexical.py` (`Span`, `spans`) | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` |
| `.dev/wt11a/src/upms/index_jobs.py` (`evaluate`, `_record_prune_conflict`) | `a4b8cae8a3558ab84cb7c883a83f94229682a2e4a50000e675c5778ce9b44c2f` |
| `.dev/wt11a/src/upms/daemon.py` (diff only) | `bd8b8fbc3c6ef7f27cad56795b8b42e28cdfe745a01c0a193c8f9b36380d1739` |
| `.dev/wt11a/src/upms/README.md` (diff only) | `c19eda9046fda265c3809c305fc53480d36f6d51307f22555427383ec0ffb569` |
| `.dev/wt11a/tests/README.md` (diff only) | `ab121d73c38b1f9a7a28cca13e3b2123480ccc1cc6f76fbb87070a8a76aa3a87` |
| `.dev/wt11a/tests/review_mutants.py` (runner and `c11a` entries) | `d2d125295d55694749055f1d59b9db8aa14ae87d10803655fcde91793feb6a05` |
| `.dev/wt11a/tests/test_increment11a.py` (diff only) | `0f5b069415104b5362b94df46056782125221742fe094757f891271bf4f85f45` |
| `.dev/wt11a/tests/test_increment11a_db.py` | `bd6f674597aac0ca96bbf25725a867e0482c8505d4c07a1aa479d7a6f117dff1` |
| `.dev/logs/wt11a_t9.log` | `61e6c84cce5d20850f1ddf42bd9a5626fc0c68673d5fb403501b4dcfb70ce9ac` |
| `.dev/logs/wt11a_t10.log` | `2a7bff1ce0f66c1e3aeee350f7727481c42c7250b5e2604ff4eb3970a589ca19` |
| `.dev/logs/wt11a_unix3.log` (in progress when read) | `be1a78a2a6dc5335bba47ca4f0dd22f5c731782d02ab1c419cde389d0955cfb8` |

**Logs:**
- `wt11a_t9.log` ends "Ran 39 tests … OK, exit 0".
- `wt11a_t10.log` ends "Ran 76 tests … OK, exit 0". It is not named in the request.
- `wt11a_unix3.log` had no summary line yet.
- No `m11a8_s*.log` existed under `.dev/logs/` when I looked.
- None of the logs names its commit, so I count none of them as evidence for `94b567a`.

I did not re-read the round-one request or the Astra review; I relied on the scope statement the request makes about them.

## 3. SERIOUS CHALLENGES

**No new SERIOUS CHALLENGE.** The status of the earlier challenges is unchanged:
- SC-I11A-01 and SC-I11A-03 remain with their owners as owner questions.
- SC-I11A-02 remains open. I-209 now also records N-6's sub-question (whether an unembedded A delta counts against absence).

## 4. Disposition of N-1 to N-10

| Item | Disposition |
| --- | --- |
| **N-1** window prefix unstable | **Partly repaired.** When every block in a window is fully evaluated, keys `(commit position, revision)` give a stable order across segments, the delta, gaps and scopes. The cursor filter, the trim to the first 200 keys and `next_cursor` are then correct: I traced CAP-1 with one segment, with two segments plus a delta, with two interleaved scopes, with coordination records and with identifiers, and found no loss or repeat. **But** the cursor passes over population that the window did not evaluate (R3-1), and a rendering's presentation depends on block and window boundaries (R3-3). So the README's claim that "no layout or scan order can move a candidate between windows" is false. |
| **N-2** cap on formula leaves | **Repaired.** Leaves get `budget_only` (`search.py:839`; `e2.evaluate` passes the same `stop` to `lookup` and `jobs.evaluate`). The cap acts only on `out.hits` after a whole block. `next_cursor` is the 200th key of hits that are all greater than `after`, so a window continuation always progresses. |
| **N-3** exact item proposed | **Repaired**, with a residue. Window 0 confirms each would-be proposal against every member over the full population (`_exact_elsewhere`), and treats "unknown" as exact. Later windows serve no proposals. Residue: a withheld proposal is not reported (R3-6). |
| **N-4** eligibility unbounded | **Partly repaired.** `Snapshot` checks the budget every 256 spans and reports `population/eligibility` as unevaluated. Still unchecked are: the `lexical.spans` fetch, `_rendering_eligible` for each rendering span after a stop, `_population`'s `_record_rows`, and the new key sort of the whole population after the cursor (R3-8). Up to 256 `authz.readable` calls can run past the deadline, which matters for the 0.2 s orientation cap. Acceptable as a disclosed limit. |
| **N-5** false absence over coordination records | **Repaired.** When there are coordination records, any member with a structural atom sets `complete = False` with `structural_atom_not_evaluated` (`search.py:794–799`). This runs in every window, since `records` is recomputed in full. I-208 discloses that `key:` atoms are not resolved against coordination keys. |
| **N-6** A delta and absence | **Open, owner question.** Now disclosed in I-209. |
| **N-7** deep windows unreachable | **Repaired** for rework: a window evaluates only the population after its cursor. Two residues remain: each window still fixes the whole population's eligibility (N-4), and a later page of the same window re-executes it, so a budget event that differs under load is refused as `search_projection_changed` (Low; the second half of N-7 is unchanged). |
| **N-8** evaluation ordering identity | **Repaired.** `evaluation_ordering` is recorded in the plan, and `retrieval_ordering` is reported at `session_open`. |
| **N-9** query vector in later windows | **Repaired** (`search.py:1284–1286`). Later pages of window 0 still compute it, which is consistent with proposals belonging to window 0. |
| **N-10** tests | **Partly repaired.** New tests pin `WORK_BUDGET`, `CANDIDATE_CAP` and `CLASS_CAPS`, and M5 now goes through `status`. Not addressed: `test_R2_F08`'s kill mechanism, the fragile checkpoint mutant (now predicted to survive, R3-7), and the 60 s fixture budget, which keeps every real-budget interaction out of the suite. |
| Limit "ordering within a window" | **Recorded** in I-207. |

## 5. New findings

### R3-1 — High, blocking: a window continuation's cursor passes population the window did not evaluate, so candidates are lost and the chain ends "complete"

**Location:**
- `search.py:817–872`: inside a block, members, scopes, and E1's delta-then-segments order are evaluated in turn, not in key order.
- `search.py:866`, `:880–887`: the cap or the trim sets `capped` and `next_cursor = ordered_keys[-1]` without regard to which parts of the window went unevaluated.
- `search.py:1507–1511`: the window continuation is issued whenever `capped`.

**Cause:** the cursor is sound only if every population item with a key at or below it was evaluated. Within a block, evaluation is not in key order:
- `index.Snapshot._evaluate` scans the delta first (`index.py:593`). The delta is every span above the lowest segment's watermark, so after an APPEND it includes every non-lowest segment.
- `by_scope` runs one scope after another.
- Members run one after another.

A work-budget stop, or any other unevaluated part (index key, segment integrity, unreadable canonical text), can therefore leave keys below the 200th found key unevaluated. The continuation then starts after the cursor, so no later window ever evaluates them.

**Counterexample 1** (two scopes, fake clock as in `test_F03`, cap patched to 2, default `BLOCK_ITEMS`):
1. Scope A has a1, a2 and a3 at positions 1, 3 and 5; scope B has b1 and b2 at positions 2 and 4. All five contain `w`, and E1 is built in both scopes.
2. The single block evaluates A, which finds a1, a2 and a3. The deadline passes before B's E1 scan, so B's parts are `unevaluated/work_budget`.
3. With three hits above the cap, `capped` is set, the window keeps a1 and a2, and `next_cursor = (3, a2)`.
4. Window 1 runs with a fresh budget over the items after `(3, a2)`. It finds b2 and a3 and is complete and not capped. It reports total `{value: 4, status: exact}`, envelope `complete`, and no event.
5. **Result:** b1 is never released, and the chain's last answer claims an exact total of 4 where 5 items match.

**Counterexample 2** (one scope, at the real cap of 200):
1. Scope S has segment 1 (positions 1–1000) and an appended segment 2 (1001–2000). Block 0 holds all 2,000 spans, and 300 of the segment-2 spans match.
2. The delta scan confirms segment-2 spans canonically, one by one, and finds 200 or more matches. The deadline passes before segment 1 is opened.
3. The cursor becomes the 200th segment-2 key. Every segment-1 key is below it.
4. **Result:** every segment-1 match is lost for the whole continuation chain. This is the ordinary shape, because the slow canonical scan of "delta" spans is exactly where a 1 s recall budget runs out.

**Third case:** generation stops for the budget with fewer than 200 block hits, but identifier hits, which are evaluated over the whole population at `search.py:875`, bring the total above 200. The cursor can then lie beyond every unevaluated block.

This contradicts:
- D2 §7.4 and D4 §16: "keeps what it checked and reports the unevaluated part", not "skips it in the continuation".
- Core §9 (line 822): "a continuation token, never a claim of completeness".

**Bounded repair:**
- Record, per window, the smallest key of any item that a stop or an availability failure left unevaluated.
- Never let `next_cursor` reach it. Keep only hits with keys below that item, and set `next_cursor` to the largest of those kept.
- If no hit qualifies, issue no window continuation and leave the answer budget-limited, so that a retry is required.
- Add tests:
  - two interleaved scopes with the deadline between them;
  - an APPEND segment with the deadline after the delta;
  - identifiers combined with a budget stop.

### R3-2 — Medium, blocking: the total's status in the last window ignores earlier windows' unevaluated parts

**Location:** `search.py:1469–1474` and the token fields at `:1503–1511`.

The value is cumulative (`answered + len(hits)`), but `complete`, the events and the status describe only the current window. The token carries `c`, `n`, `e`, `s` and `f`, and nothing records earlier incompleteness.

**Counterexample** (independent of R3-1):
1. Window 0 is capped. One span with a key below the cursor could not be read canonically (`canonical_or_key_unavailable`), or a span is `atom_not_representable` for the plan. Window 0 reports it, and its status is `lower_bound`.
2. The last window contains no such span, so it is complete. It reports `{value: answered + n, status: exact}`.
3. **Result:** D4 §10.5 defines `exact` as "every segment and the delta were evaluated". Here they were not, and the matching count is unknown.

The E1 fast path at `index.py:598` makes this more likely: a segment with no rows after the cursor reports `evaluated`, so an unavailable segment seen in window 0 vanishes from later windows.

**Bounded repair:** carry a flag in the window continuation meaning "an earlier window left a non-cap part unevaluated". When it is set, the last window reports `unknown` (or `lower_bound` when a cap was also reached) and names in coverage that earlier windows were incomplete. Add a test with an unreadable span placed before the cursor.

### R3-3 — Medium, blocking: whether a rendering is presented depends on block and window boundaries, so it can be duplicated and mislabeled

**Location:** `index.py:382–386` (`_present_renderings`: `span.citation not in out.matches`) and `e2.py:365` (the same test). Both run over the block's subset `snapshot.spans = tuple(spans)` (`search.py:832`).

A rendering R whose rendered text matches only in text copied from its source S (an empty answer after `rendering.project`) is shown only when S's span is not among the execution's matches. Matches now cover one block. R's key is its own commit position, which is later than S's, often by far more than 2,000 spans, since `add_rendering` is a later edit.

**Counterexample:**
1. S contains `alpha`. Add 2,000 or more unrelated spans. Then add R, a rendering of S that inserts text elsewhere and copies `alpha`. Build E1.
2. Search `alpha`.
3. **In one block** (or before the redesign): S is matched, and R is satisfied but not presented. Total 1.
4. **Across blocks** (and equally when the window cursor falls between S and R): R's block holds no match for S. R becomes an exact item with `via: rendering_insertion` and no ranges, so the total is 2.
5. **Result:** the same plan over the same population gives 1 or 2 items depending on how many spans lie between S and R, or on the cap. The second item claims a rendering-insertion match where no inserted text matched (D4 §9.4, §10.5 `items[].via`; RT13).

**Bounded repair:** decide presentation over the plan's population, not the block. For each rendering in a block that is satisfied but not matched, evaluate its cited source span too: add the cited span to the block's subset for this decision only, or confirm it the way `_exact_elsewhere` does. A source that matches suppresses the presentation whichever window the source falls in. Add a test with R more than `BLOCK_ITEMS` after S (patch `BLOCK_ITEMS = 1`), and one with the cursor between S and R.

### R3-4 — Medium (non-blocking, or a limit with a measured bound): block evaluation multiplies segment decoding and connections

**Location:** `search.py:829–840`, `index.py` `select_candidates` (one summary, statistics and postings decode per call), `e2.lookup` (one postings decode per call), and `index_jobs.py:214` (a new PostgreSQL connection per `jobs.evaluate`, to read `e1_pruning_incident`).

Each block runs `jobs.evaluate` for every member and every scope present in the block. Each call opens a connection and decodes, in full, every segment that holds any of the block's spans. A scope with one 200,000-span segment spans about 100 blocks, so for a rare term the segment's postings are decrypted and decoded about 100 times per member per window, where the old design decoded them once.

All of this runs under the budget checkpoints, so it is not a cap overrun. It turns queries that used to complete into `work_budget` answers, which then feed R3-1. I-207 ("a block's work past the cut is evaluated again by the next window, never more") does not disclose it.

**Bounded repair:** either
- read the incident flag once per search and keep decoded segment postings for the duration of one `execute` (this needs a stated exception to "no decrypted postings are retained between evaluations"), or
- evaluate each (member, scope) once per window over that scope's population after the cursor, and take the cap decision from the merged key order.

Otherwise, measure the factor and record it as a limit.

### R3-5 — Low: pruning-incident containment now covers one block, not the scope's execution

**Location:** `index.py:595–611` together with `index_jobs.py:214–219`.

Previously, a false-negative prune detected in segment X rescanned every segment pruned earlier in the same execution. Now an incident detected in block k disables pruning only for later evaluations, through the persisted `e1_pruning_incident`. A segment Y pruned in an earlier block of the same window is not rescanned.

**Counterexample:**
1. Y is the lowest segment (positions 1–3,000); X follows (3,001–6,000). Both have a dictionary defect for `w`. Span y at position 10 and span x at 5,000 contain `w`.
2. **Old design:** y is found, through the rescan.
3. **Now:** block 1 prunes Y and loses y. Block 3 detects the incident through x.
4. **Result:** the window reports `pruning_disabled`, which is honest, but y is lost for this continuation chain, since its key is below the cursor.

Requires an index defect, so the severity is Low.

**Repair:** on an incident in scope s, re-evaluate the window's earlier blocks for scope s with `prune=False`, or state the limit.

### R3-6 — Low: proposals withheld by `_exact_elsewhere` are not reported

**Location:** `search.py:1024–1030`, `:1035–1056`.

When the confirmation is incomplete, every wanted revision is treated as exact and dropped silently. Incompleteness includes running out of the budget, an unbuilt E2, an E2 delta under a structural member, and `atom_not_representable`. `_exact_elsewhere` never calls `note`, so in a capped window 0 under load the answer can show `similarity.status: evaluated` with no proposals and no event, while uncapped the same chunks would be proposed.

**Cost:** at most K = 50 chunks, so up to about 50 revisions plus their renderings. That is one `jobs.evaluate` per member per scope that holds any of them, under `budget_only`.

**Repair:** count the withheld proposals, add a skipped entry (`similarity proposals`, reason `exact_status_unknown` or `work_budget`), and note `work_budget` when it applies.

### R3-7 — Medium (tests): new tests do not discriminate what they claim, and one mutant cannot terminate

The pending mutant run will settle the two predictions below.

- **`c11a_r3_cursor_ignored` cannot terminate.** With the cursor ignored, every window again returns r0 and r1 with `next_cursor = r1`. `RepairsThree.walk`, like the CAP-1 and H2 loops, follows continuation tokens without a bound, so the test loops until `run_suite`'s 900 s `subprocess.run` timeout. `TimeoutExpired` is not caught in `review_mutants.py` (lines 474–481 and 4013), so the whole mutant run is likely to abort rather than record a kill. **Repair:** bound the loops (for example at `len(revisions) + 2` windows) and assert that each window makes progress.
- **`c11a_r1_no_checkpoint_inside_routes` is now predicted to survive.** Under `test_F03`'s fake clock (0.3 s per call, budget 1.0), the ticks are:
  - `started`;
  - the scope loop, at 0.3;
  - `Snapshot`'s new checkpoint at count 0, at 0.6;
  - the block check, at 0.9;
  - the first delta-scan checkpoint, at 1.2, where the scan stops.

  With the mutant, the delta scan consumes no tick, so the 1.2 tick falls at `evaluate_segment`'s checkpoint. That yields an `E1 segment/work_budget` part, which the test accepts as "inside". **Repair:** assert `part == "E1 delta"` and a positive span count.
- **N-5 test's absence assertion does not discriminate.** E2 is not built, so the structural leaf is `e2_unbuilt` and absence is withheld with or without the guard. Only the reason-string assertion kills the mutant. **Repair:** build E2 so that, without the guard, absence would otherwise be stated.
- **N-4 test is white-box.** It constructs `Snapshot` directly; nothing checks the `population/eligibility` coverage entry or the search outcome.
- **N-2 has no mutant**, and its test would pass under any cap placement that the current code can express.
- **Missing cases:**
  - two interleaved scopes;
  - a budget stop in a capped window (R3-1);
  - a rendering more than one block after its source (R3-3);
  - an earlier window's unevaluated part (R3-2);
  - a coordination record placed across a window boundary.

  `BLOCK_ITEMS = 1` makes every block one revision, which hides the within-block ordering of R3-1.

### R3-8 — Low: unchecked work per window

**Location:** `search.py:808–813` and `:858`.

- `items` is built and sorted over the whole population after the cursor, O(P log P), before any checkpoint.
- Coordination matching inside a block has no checkpoint. The old loop checked `stop()` per record. A block of up to 2,000 coordination records is analyzed three times per lexical member after the deadline may already have passed.
- Each `jobs.evaluate` opens a connection before its first checkpoint.

All of this is bounded by one block or by P, but it can exceed the 0.2 s and 1 s class caps.

**Repair:** checkpoint every 256 coordination records, mark the rest unevaluated (and feed that into R3-1's clamp), and sort per scope with a merge.

### R3-9 — Low: coverage after the cap counts spans only

**Location:** `search.py:866–872`, `:817–823`.

The `population after the cap` and `population blocks` entries count spans only. Coordination records not reached are not counted, so the unevaluated part is understated (D4 §10.5, "reports what was not evaluated").

**Repair:** add a records count.

### R3-10 — Low (limit): records that become eligible between windows, keyed before the cursor, are skipped silently

The digest refusal of the previous design is gone. A record that becomes readable between windows, for example when a grant is restored or a tag removed, and whose key is below the cursor, is never answered in the chain, and nothing says so. D4 §10.9 asks only that eligibility be revalidated, so this is a defensible limit, but I-207 should state it.

**Confidentiality:** I found no leak on the new paths.
- The cursor and `n` are encrypted, authenticated and bound to principal and session, and are computed from eligible items only.
- The coverage counts after the cursor count eligible items.
- `_exact_elsewhere`, the E1 and E2 fast paths, and `Snapshot`'s stop all work within the caller's eligible population.
- The E2 fast path skips the `output_ineligible` check only for segments that hold none of the population.

## Recommendation

**NO-PASS for increment 11a within its stated scope** (not a PASS of record).

It rests on these counterexamples:
- **R3-1:** a capped window with a budget stop or an unavailable part loses candidates whose keys are below the cursor, and the chain ends with total `exact` and envelope `complete`.
- **R3-2:** the last window's total is `exact` although an earlier window left a part unevaluated.
- **R3-3:** the same plan over the same population returns a rendering as an extra, mislabeled exact item depending on how many spans lie between it and its source.

R3-4, R3-5 and R3-10 may be resolved as stated limits; R3-6 to R3-9 are bounded repairs.

**What I checked:**
- key construction, sorting, `_blocks`, the cursor filter, the cap check and the trim, and `next_cursor` against one and two segments, a delta, gaps, two scopes, coordination records, identifiers, renderings, key ties (none possible: a revision has one home scope and one position) and eligibility changes between windows;
- N-2's checkpoint wiring through `e2.evaluate`, `lookup` and `index._evaluate`;
- `_exact_elsewhere` and the proposal guard;
- `_total` and the continuation token fields;
- the E1 and E2 fast paths, including pruning-incident handling, coverage counts and absence;
- `Snapshot`'s stop;
- N-5's guard;
- the N-8 and N-9 wiring;
- every new and changed test and the nine `c11a_r3` mutants.

## Disclosures

- **Material findings:**
  - blocking: R3-1 (High), R3-2 and R3-3 (Medium);
  - non-blocking: R3-4 and R3-7 (Medium); R3-5, R3-6, R3-8, R3-9 and R3-10 (Low).
- **Realized results and null envelope:**
  - I produced only hash and Git observations and static traces.
  - I reviewed the tails of three logs that do not name their commit.
  - I ran nothing.
  - I establish nothing about suite success, mutant outcomes (the two mutant outcomes in R3-7 are predictions), latency, the cost factor in R3-4, retrieval quality or concurrency.
- **Variants:**
  - I evaluated no variants by execution.
  - By reasoning, I traced cap values 2 and 200 and `BLOCK_ITEMS` values 1 and 2,000.
  - Layouts: one scope and two interleaved scopes; one segment, two segments, and a delta.
  - Budget expiry: between scopes, after the delta, and inside the coordination scan.
  - Plans: a lexical-only plan, a structural formula, and an identifier plan.
  - I also traced the old design at `596a818` for the R3-3 and R3-5 comparisons.
- **Recorded tensions against D1 and D2:**
  - I searched D2 1.11 §6 (items 3 and 4) and §7.1 to §7.4, annex R4 and R5, D4 0.51 §9.4, §10.3 to §10.5, §10.9 and §16, and core 6.29 §10.1 and line 822 (partial coverage with a continuation, "never a claim of completeness").
  - I relied on the round-two review's statement of the D1 tension table and did not re-derive it.
  - I found no new recorded tension against D1 or D2.
  - R3-1 and R3-2 rest on D2 §6 item 3 and §7.4 and on D4 §10.5 and §16; R3-3 rests on D4 §9.4 and §10.5; R3-4 and R3-8 rest on D2 §7.1 (`W_exec`, `W_elig`) and §7.4.
