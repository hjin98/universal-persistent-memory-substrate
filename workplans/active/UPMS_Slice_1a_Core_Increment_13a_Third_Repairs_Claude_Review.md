# UPMS Slice 1a-core Increment 13a Third Repairs Review (Claude)

## 1. Reviewer, harness and date

- **Reviewer:** Claude, Anthropic family, Opus 5.5 (`claude-opus-5-5`). I am the "(Claude)" reviewer of the request's §4, independent of Sol (OpenAI), who made the repairs. Claude changed nothing in this round.
- **Harness:** Claude Code (Claude Agent SDK), as a read-only subagent. I used file reads, grep, `sha256sum` and read-only `git -C .dev/wt13` (`log`, `status`, `diff 231401b b130c75`). I wrote no files and ran no tests or programs that write.
- **Date:** 23 November 2026.
- **Astra's third review:** I read it for F-I13AR2-A01 and L-I13AR2-A02.

## 2. Files and hashes checked

Every hash below matches the request's table. The worktree is at `b130c75`, whose parent is `231401b`, and `git status --short` is empty. I reviewed the full diff: 8 files, +314 −60.

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13a_Third_Repairs.md` | `c80bb15cf8b93e14a1fef7832bcd96e2fcd75fb4b9a6f6d8f2e4cf545b56b33b` |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13a_Second_Repairs.md` | `952b67a28d5eb1818cdbc1d625dd352cf1a9c85a93f399b65cad81d2b4972774` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Second_Repairs_Claude_Review.md` | `52f9d4de3b20c1bc6194d670f670e58b176ad236934c1b79b36caeb2770842ae` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Second_Repairs_Astra_Review.md` | `cd88b79b5f76eb6069326e915866644533a82634693e9b31f5ec03927ea7556b` |
| `.dev/runs/s13ar3/brief.md` | `5bb4fbc56764643b6a7ece68ac1c496d371582bda680e96ea0b657932642006e` |
| `.dev/runs/s13ar3/report.md` | `00d828618335f38f326642e1931e395bd4ae694e0341481f835cd292ac4cf17e` |
| `.dev/runs/s13ar3b/brief.md` | `71acf1485512898c4eb26d0befe26927d40ba479711c507b47c012a964975bd3` |
| `.dev/runs/s13ar3b/report.md` | `5e6e4be696e22ad06d46d1d30a08973305b9647c93920ba41a2a413cd3d72044` |
| `.dev/wt13/src/upms/README.md` | `8efe0bb87210e3f9f7dbd548d8dc53de94373220e037b954717658a3fdafe14a` |
| `.dev/wt13/src/upms/coordination.py` | `059b391d6db145c97b7204a464b55045fd2896f8c76f851976e90b34d9f1c6fa` |
| `.dev/wt13/src/upms/delivery.py` | `9fabf26997cd7f210e503912d7bbbd4636c605406d61a4c16cf91c7c0492fb88` |
| `.dev/wt13/src/upms/overview.py` | `8f04888974e0483ae19e3a95b04e3bf5f6acf6f5333c89ad6da6c93a988c647b` |
| `.dev/wt13/tests/README.md` | `c9bd2d5d65a891e3dee1cefe7dbc8419ccab0df7e97c6ab88897de2decd886cd` |
| `.dev/wt13/tests/review_mutants.py` | `a301351131d6b7947d3db8bb43b1200f45bab2776457161520a1e79c52e41f5a` |
| `.dev/wt13/tests/test_coordination.py` | `5aa634a22944c26461e8760a3958df0a317b6152eb5cb50333e5e050ca4fc070` |
| `.dev/wt13/tests/test_overview.py` | `8db022688a600a42e40e8798e22d06220b3e7f0ab901b8af28b7d9eab91350b8` |
| `.dev/wt13/src/upms/reads.py` | `2b5a88b789abf1de65f4ff4f1f131baa302ca3c9c5aafa467f5a4f736b1122ce` |
| `.dev/wt13/src/upms/release.py` | `2eebf734c6b04a595aa4c5eeeb0b340a091f5d83df8a93111cb66b6e8e6f5947` |
| `.dev/wt13/src/upms/capture.py` | `a9b19ae85fd7ab6d993fc2d70aba796e6b0e9541c850d0c35b8d3c73795692de` |

## 3. SERIOUS CHALLENGE

None. SC-I13A-A01 stays open with the owner (I-120).

## 4. Disposition of my third-review findings (and Astra's)

**R3-1 (truncated `expand`): repaired, with a residual limit (R4-2).**
- **Repair:**
  - The 240-byte cap now applies only when `revision is None` (`coordination.py`, `projection_rows`).
  - A targeted `expand` serves all of `reads.LAYERS`: `full` and `excerpt` both carry the whole value.
  - A value that does not fit gets `budget_limited`, with `next_calls` offering `upms_expand{revision, detail: "index"}`. This is passed through `delivery.read`'s new `budget_next_calls` for the zero-bound branch, and through `NothingFits` otherwise.
  - Values over 65,536 characters are refused before tokenization.
- **Tests:**
  - `test_R3_hub_excerpt_is_capped_and_expand_serves_whole_value`: the hub truncates; `expand` returns the original at `full` and `excerpt`, with `detail: "full"` in the envelope.
  - `test_R3_large_expansion_is_budget_limited_with_a_usable_next_call`.
  - `test_R3_full_value_that_does_not_fit_has_no_truncated_page`.
- **Mutants:** `c13a_r3_expand_truncates_value`, `…_no_full_layer` and `…_missing_budget_hint`.
- **The fix round** (`s13ar3b`): the line of a compact `index` page has no top-level `revision_id`. Changing the test, not the code, was right: the index metadata never included that field. I-119 now says which fields identify the line.

**R3-2 (interpretation label lost under payload loss): repaired.**
- **Repair:** `_decision_labels` derives "cites an interpretation" from the canonical `record.kind = 'rendering'` of a readable basis revision, adds that revision to the line's sources, and no longer reads the sealed document.
- **Test:** `test_R3_interpretation_label_survives_a_retired_unit_key`, which also checks that the rendering is a release item.
- **Mutant:** `c13a_r3_unavailable_decision_loses_label`.
- **Consequence (observation R4-3):** the label is now relative to the reader. It is hidden when the reader cannot read the rendering. I-115 states this; see §6.

**R3-3 (unions understated past 64 dependencies): repaired.**
- **Repair:** `Projection.line` returns `None` when a line has more than 64 distinct dependencies. `pack` skips such lines, counts them (`omitted`), sets `partial`, folds the count into the fingerprint, and states the omission in the text. Below the bound, classes and tags are unioned over every dependency.
- **Test:** `test_R3_change_unions_all_references_or_is_omitted_as_a_unit`.
- **Mutant:** `c13a_r3_change_uses_only_displayed_sources`.

**Astra's F-I13AR2-A01 (counted relationships lose their provenance): repaired as specified.**
- **Repair:** `Relationships._support` adds the supporting revisions of every relationship, displayed or only counted: conflicts, unknown conflicts and duplicate cues. It stops one entry past the bound, enough to force the line's omission.
- **Tests:**
  - Astra's ninth-claim trajectory: the X class, the tag and the release membership reach a later note's classes.
  - Per-kind ninth-peer tests.
  - The test that a line over the bound is omitted as a unit.
- **Mutants:** one per kind, plus one for the partly sourced line.

So my answers to the request's §3 item 2 are:
- **Can a counted fact lack its sources, classes or tags?** No, below the bound.
- **Can an omission go uncounted?** No: `total` includes omitted lines, `remaining` covers the pageable ones, and `omitted` counts the rest.

The rule has a side effect, which is the blocking finding R4-1.

**Astra's L-I13AR2-A02 (input-sized steps outside the checked loops): accepted as a stated limit.** I-118 names the pair iterator and the checkpoint deduplication.

## 5. New findings

### R4-1. Medium, **blocking**. The dependency rule makes a readable coordination record unreachable through `expand`, and drops it from the hub, once its duplicate cues exceed the bound. The threshold is realistic.

**Location:**
- `coordination.py`, `Relationships.duplicate` and `_support`: every cue, including those that are only counted, adds the peer's revision and its registry revision.
- `coordination.py`, `_relationships`: cues come from `similar()` over labels, and its shared-token criterion matches any common word, stopwords included (`[^\W_]+`).
- `overview.py`, `Projection.line`: a line over 64 dependencies returns `None`.
- `overview.py`, `pack`: the targeted line is skipped, giving `returned: 0, omitted: 1`.

**Counterexample.**
1. Take 33 open `commitment` records in the personal scope, each under its own registry key, whose labels share one word: "release notes", "release date", "fix the build" with "update the docs", and so on.
2. Each record has 32 duplicate cues, and each cue adds 2 dependencies. With the record's own revision and key revision, that makes 66 dependencies, over the limit of 64.
3. Explicit `upms_expand{revision: any_of_them, detail: "full"}` returns no line: `returned: 0`, `omitted: 1`, "Lines omitted because of the source dependency limit: 1." The record's value cannot be reached through any 13a surface. `index` is omitted the same way.
4. Every such line also leaves L0 and L1, appearing only in the omission count.

**Why this blocks.** It contradicts D4 §10.8 (`expand` at `full` returns the whole revision) and core §6.9 and D4 §11.1 (open coordination records are shown). This is the same class of defect as R3-1.

**Why it is new.** Before this round, cues past 8 were only counted and the line stayed. Cues are inert proposals (core §5.4), yet they now remove the record that carries them. Same-key conflicts can cause the same cliff, at about 64 open records on one key, which is rarer.

**Bounded repair:**
1. **The explicit path is required.** For a targeted `expand`, never omit the target line. Collect every dependency of the one line inside the checked, deadline-bounded relationship loop, with no cap at 64, and release them all. Keep the display caps.
2. **For the hub, one of:**
   - let overflow cues past 8 assert nothing about the omitted records: no count, only "more possible duplicates may exist; expand the record". They then need no provenance, and do not count toward the line's dependency bound;
   - tighten the shared-token criterion so that stopwords and very short tokens do not match (§23's heuristic latitude);
   - state the hub cliff as a limit under D-147, with its threshold, and measure it at pilot size.
3. **Tests:** a test with 33 records sharing a label token, for both the hub and `expand`, and a mutant that omits the targeted line.

### R4-2. Low; a limit to state in I-119. The whole value is unreachable above the content bound.

- **Location:** `overview.py`, `get` and `pack`, with `delivery.CLASS_LIMITS["recall"] = 4000`. The value is counted twice, in the JSON and in the text, so in practice about 2,000 tokens of value fit, or about 8 KB of English text. Values over 65,536 characters are refused outright.
- **Counterexample:** a 20 KB value (capture accepts up to 1 MiB) gets `budget_limited` at every layer. The offered `index` call does not carry the value.
- **Assessment:** this follows D4 §10.10, which allows the envelope alone with a smaller-layer next call. But the request's question "is the whole value always reachable?" has the answer no.
- **Repair:** state it in I-119, with escalation (§10.6, I-73) or a value continuation owed to a later increment.

### R4-3. Observation. The interpretation label is now relative to the reader.

A reader who cannot read the rendering, or a rendering made inactive by a later correction (13b), removes "cites an interpretation" from a decision that was taken on it. This follows I-115's reconciliation with AC1. Increment 13b should decide whether an inactive but formerly cited interpretation keeps the label.

**Regression check.** Apart from R4-1, I found none.
- `delivery.read` keeps its previous behavior when `budget_next_calls` is `None`.
- `None` lines are handled wherever lines are consumed: `pack`, `partial_page`, `assemble`'s insertion of the task overlay, and the `checkpoints` and `overlay` callers.
- Paging stays consistent: `fingerprint` includes the omission count, and `remaining` uses the pageable total.
- Value comparison still uses the original values.
- The nine `c13a_r3_` mutants each target their intended assertion.

## 6. Disposition of the revised readings

| Reading | Disposition |
| --- | --- |
| I-115 | **Accepted.** It covers the canonical interpretation label and its release, and the label's dependence on the reader (R4-3). |
| I-118 | **Accepted for what it states.** It must add R4-1's consequence: inert cues can omit the record that carries them, with the threshold given. Otherwise repair as in R4-1. The L-I13AR2-A02 limit is correctly stated. |
| I-119 | **Accepted, with R4-2 to add:** above the bound the value is unreachable, not only `budget_limited`. Also R4-1's explicit-path exception once it is repaired. The identification of compact `index` lines is correct. |

## Decision

**NO-PASS for increment 13a within its stated scope, on R4-1.**

- **Counterexample:** 33 open same-kind coordination records whose labels share a word make each of them unreadable through `expand`, and absent from the hub. This was introduced in this round.
- **Repair:** the explicit-path repair is required. The hub may instead take a repair or a stated limit, both bounded above.
- **What I checked:**
  - R3-1 to R3-3 and Astra's A01 and A02 against code, tests and mutants;
  - dependency, class, tag and release coverage for every counted relationship and every `Change` reference;
  - omission accounting in `pack` and `partial_page`;
  - reachability of the value through `expand` at each layer and through `next_calls`;
  - the changed `coordination.py`, `overview.py`, `delivery.py` and the tests for regressions.
- **Status:** apart from R4-1, the third repairs are sound.
- **Any later PASS** stays conditional on the full suite, the Unix run and every `c13a_` mutant being killed by its intended test.

## Closing answers

1. **Material findings:**
   - **R4-1, blocking:** the dependency rule drops a record from `expand` and the hub because of its inert duplicate cues.
   - **R4-2, a limit:** values over the content bound are unreachable.
   - **R4-3, an observation:** the interpretation label depends on the reader.

   R3-1, R3-2, R3-3, F-I13AR2-A01 and L-I13AR2-A02 are repaired or stated.
2. **Realized results and null envelope.** I produced and ran none. I took the reported results as reported: 142 tests OK with 3 skipped; 26 offline tests; 505 anchor definitions with 0 invalid.
   - **Examined:**
     - the full `231401b..b130c75` diff;
     - `Relationships`, `_relationships`, `projection_rows` and `_decision_labels`;
     - `Projection.line`, `pack`, `partial_page` and `get`;
     - `delivery.read`;
     - the new tests, the new mutants and the revised readings;
     - both fix-round files;
     - Astra's third review.
   - **Not examined:** live PostgreSQL behavior, timing, the pinned tokenizer, actual mutant kills, and the frequency of label tokens in real pilot data.
3. **Variants evaluated.** None. I gave alternative hub repairs for R4-1, chosen from no results.
4. **Recorded tensions against D1 and D2.**
   - **Where I relied on them:** D4 §10.8, §10.10 and §11.1, and core §5.4 and §6.9. Beneath them are D1 1.22 F-2 (interpretations as basis) and D2 1.11 §2's reference tokens.
   - **What I searched:** I did no new search this round. I relied on my round-one search and on Astra's second-round tension table.
   - **What I could not reach:** native issues and owner conversations.
   - **What I found:** no tension affecting these repairs.
