# UPMS Slice 1a-core Increment 13a Fourth Repairs Review (Claude)

## 1. Reviewer, harness and date

- **Reviewer:** Claude, Anthropic family, Opus 5.5 (`claude-opus-5-5`). I am the "(Claude)" reviewer of the request's §4, independent of Sol (OpenAI), who made the repairs.
- **Same family:** one line of `tests/test_overview.py` is Claude's integration fix. I share a family with its author, so my assessment of that line (§4) is not independent; Astra covers it.
- **Harness:** Claude Code (Claude Agent SDK), as a read-only subagent. I used file reads, grep, `sha256sum` and read-only `git -C .dev/wt13` (`log`, `status`, `diff b130c75 def7a8c`). I wrote no files and ran no tests or programs that write.
- **Date:** 23 November 2026.
- **Astra's fourth review:** available to me, but I relied on the request's summary of F-I13AR3-A01 and checked it against the code.

## 2. Files and hashes checked

Every hash below matches the request's table. The worktree is at `def7a8c`, whose parent is `b130c75`, and `git status --short` is empty. I reviewed the full diff: 6 files, +286 −68.

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13a_Fourth_Repairs.md` | `58793ee80bd003abaa4a841dafa0fca6659bfe9cc7105ad57e294a4e6ae30622` |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13a_Third_Repairs.md` | `c80bb15cf8b93e14a1fef7832bcd96e2fcd75fb4b9a6f6d8f2e4cf545b56b33b` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Third_Repairs_Claude_Review.md` | `effa57c063e8723e6c4f5fd74242d43a1eb4123497ff0e85e4aace02de31ad7f` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Third_Repairs_Astra_Review.md` | `3cb1fadf3eb675a4cb31adc9458dfa150c779854a18a30f7e9a65d0d120e145f` |
| `.dev/runs/s13ar4/brief.md` | `039324038156dc9efa13e60c625c644a4156ae41b6796a3e0a7831d8e18149d4` |
| `.dev/runs/s13ar4/report.md` | `854942066cd0227b48ef1a5a77852c6f165c486760f9cb53155c452264006542` |
| `.dev/wt13/src/upms/README.md` | `cc9de40c1ddce58045f2f5fb802180e65149af4e9972368d64b5c0a28f944834` |
| `.dev/wt13/src/upms/coordination.py` | `06e14d8867daa32b518bb2a33d9ebe07860d81a22c1bf7ee984ac1720cd74f9a` |
| `.dev/wt13/src/upms/overview.py` | `d28fa3e6f514c64d21d9b3c8ee76206c806481f395b60600d9dae543cc6d6286` |
| `.dev/wt13/tests/README.md` | `ea42434af81462861d9dd3c4819656aa944b37d9dff8355c37c73739a6c750b6` |
| `.dev/wt13/tests/review_mutants.py` | `cc5e94d377e4f2cc9511c2ca659ddf69f9ece20fe1ee51af2940e60385764a44` |
| `.dev/wt13/tests/test_overview.py` | `824b705853a9035f0b2c9a1e6251e25ab6364789b33613402ad3cbe1bdd99763` |
| `.dev/wt13/src/upms/reads.py` | `2b5a88b789abf1de65f4ff4f1f131baa302ca3c9c5aafa467f5a4f736b1122ce` |
| `.dev/wt13/src/upms/release.py` | `2eebf734c6b04a595aa4c5eeeb0b340a091f5d83df8a93111cb66b6e8e6f5947` |
| `.dev/wt13/src/upms/capture.py` | `a9b19ae85fd7ab6d993fc2d70aba796e6b0e9541c850d0c35b8d3c73795692de` |

## 3. SERIOUS CHALLENGE

None. SC-I13A-A01 stays open with the owner (I-120).

## 4. Disposition of my fourth-review findings (and Astra's)

### R4-1 (inert cues drop records from `expand` and the hub): repaired

**Repair, in `coordination.py` `Relationships`:**
- `duplicate()` calls `_support` only for the 8 cues it displays.
- Cues past 8 set `more_possible_duplicates: True`. They carry no count and add no dependency, and the text says "More possible duplicates may exist."
- In targeted mode, `_relationships(…, revision)` pairs only the target with its peers, which is linear and checked per pair. It builds `Relationships(bounded=False)`, and `assemble` builds the line with `bounded=not targeted`.
- So `expand` never omits its target. It releases every supporting revision of its counted conflicts, collected under checks in `project(check=…)`, and keeps the display caps.
- If the read deadline expires, a targeted read raises `NothingFits(index_calls)`: an envelope-only `budget_limited` with no content and no right, in place of the earlier `position_unsatisfied`.

**Tests:**
- `test_R4_shared_word_leaves_33_records_in_hub_and_expand`: all 33 records appear in the paged L1 index and through `expand`. Each shows 8 cues and the flag, and its release set is exactly the line's own revision, its key, the 8 displayed peers and their keys.
- `test_R4_duplicate_overflow_has_no_count_or_dependencies`.
- `test_R4_expand_keeps_every_dependency_above_the_hub_limit`: 70 claims on one key; the target is returned with 61 conflicts omitted, and all 70 revisions plus the key are released.
- `test_R4_expired_targeted_expand_returns_only_a_budget_hint`.

**Mutants:** six `c13a_r4_` mutants, each targeting the intended branch. Every one would fail its named test.

**Claude's integration fix (same family):** the 33-record test now sends `expand` through the MCP session.
- This is correct. `expand` is registered for MCP only (`daemon.py` `OPERATIONS`), every other test sends it that way, and a default-grant session reads the direct-entry records the test creates.
- The change does not weaken any assertion: the hub reads still go through the CLI, and the `expand` release rows are checked.

### R4-2 (a value over the content bound is unreachable): stated as a limit

I-119 states that a value above the content bound cannot be read whole in 13a, that the index hint returns only identity and qualifications, and that a later increment owes escalation (§10.6, I-73) or a value continuation.

### R4-3 (the interpretation label depends on the reader): stated

I-115 states that increment 13b must decide whether a formerly cited interpretation keeps its label once a correction makes it inactive.

### Astra's F-I13AR3-A01 (the next call drops `task_ref`): repaired

- **Repair:** `index_calls` carries `revision`, `detail: "index"` and any named `task_ref`. It is used on the zero-content path (through `budget_next_calls`), on the non-fitting path and on expiry.
- **Test:** `test_R4_expand_budget_hint_executes_under_the_named_allowance` exhausts the default allowance, follows the returned call, and checks that the release is charged to the named task key.
- **Mutant:** `c13a_r4_drop_task_from_expand_hint`.

### Astra's L-I13AR3-A02: stated in I-119 and I-118

I-119 states that the envelope bound can drop the hint (I-77), and that the caller can then reissue `index`.

### My answers to the request's §3

**2. The simplification.**
- **Can an uncounted cue imply anything about an unread record?** No.
  - Only eligible records enter `records`, so the flag says only that at least one more *readable* similar open record exists, worded as "may exist".
  - It carries no count, no identity and no content.
  - Under the brief's D-147 decision, cues are inert proposals (core §5.4), so it needs no provenance. I accept that.
- **Can a displayed cue or a conflict lack its provenance?** No.
  - Displayed cues call `_support` for their peer and its registry.
  - Every conflict, displayed or counted (including unknowns and the unauthorized-action conflicts), calls `_support`.
  - A hub line over 64 dependencies is omitted and counted, never released partly sourced.
  - A targeted line has no bound.
- **Can any readable coordination record be unreachable through `expand`?** Not through omission. Two stated limits remain (L5-1 below, and R4-2).

**3. The next call.** It binds `revision`, `detail` and `task_ref`, which covers the allowance that Astra's finding concerned.
- It deliberately leaves out `max_content`, so the follow-up runs at the class limit. A caller who had set a smaller `max_content` must add it again.
- That is the caller's choice, not a binding defect. I note it only as an observation.

**4. Regression.** None found.
- `_relationships(records, check)` keeps its earlier behavior by default, so the hub is unchanged apart from cue overflow.
- In targeted mode, `relations` holds only the target. The unauthorized-action loop and the yield loop test membership, so they are safe.
- The release items in `pack` keep their order and are deduplicated.
- The `possible_duplicate_key_omitted` field is gone everywhere, including from the index metadata and the text.
- The re-anchored round-two and round-three mutants still name a single occurrence each.

## 5. New findings

**L5-1. Low; a limit for qualification, not blocking (D-147). A targeted coordination `expand` still decrypts every record in the scope, so at scale every layer can expire.**
- **Location:** `coordination.py`, `projection_rows`. In targeted mode the main `SELECT` still returns every coordination record of the scope, and `_open` decrypts each record's value and its registry key before `_relationships` uses only the target's pairs.
- **Trajectory:** with a few thousand coordination records, a targeted `expand` can exceed the 200 ms deadline before it reaches the target's pairs.
  - It returns `budget_limited` with an `index` hint.
  - The `index` request repeats the same assembly, so it expires the same way.
  - The record is then readable at no layer, though no line is omitted.
- **Bounded follow-up:** in targeted mode, restrict the query to the target's kind and decrypt only:
  - peers that share the target's key (values are needed only for value-dependent conflicts);
  - registry labels (for cues).

  Otherwise state in I-119 that expiry affects `index` too, and measure at pilot size before increment 16 together with F-I13aC-04. This was inherited from the round-one design and is not a regression of this round.

**O5-1. Observation.** The hub line's dependency threshold of about 64 same-key conflicts is stated in I-118, with the note that displayed cues can lower it. That is a correctly scoped limit.

## 6. Disposition of the revised readings

| Reading | Disposition |
| --- | --- |
| I-115 | **Accepted.** It covers the canonical interpretation label and states the 13b decision on inactive renderings (R4-3). |
| I-118 | **Accepted.** It states: uncounted cues without dependencies; full provenance for displayed and counted relationships; the hub's omission threshold of about 64 per line; the deadline fallback and its count; the input-sized steps; and unqualified pilot timing. |
| I-119 | **Accepted.** It states: `full` and `excerpt` serve the whole value when it fits; targeted expansion has no dependency cap and works under the deadline; the hint keeps `task_ref`, and the envelope may drop it (I-77); a value over the bound is unreachable, with escalation or a value continuation owed. L5-1's note that expiry also affects `index` should be added at increment 16 if it is not repaired. |

## Decision

**PASS for increment 13a within its stated scope.**

**Conditional on:**
- the full suite, including the re-run of the 147-test set after Claude's one-line fix;
- the owner's-terminal Unix run;
- every `c13a_` mutant, from every round (`c13a_`, `c13a_r1_` to `c13a_r4_`), being killed by its intended test.

**What I checked:**
- each of my fourth-review findings, and Astra's F-I13AR3-A01 and L-I13AR3-A02, against code, tests and mutants;
- the simplified cue rule, for any implication about unread records and for provenance;
- conflict provenance in both the bounded and the unbounded mode;
- targeted reachability on the omission, deadline and size paths;
- the fields bound in the next call;
- regressions in `coordination.py`, `overview.py` and the tests;
- Claude's integration line, with the same-family caveat.

L5-1 and the earlier limits (F-I13aC-04, R4-2, L-I13AR2-A02) remain stated limits for qualification before increment 16.

## Closing answers

1. **Material findings.** None blocking. L5-1 is a qualification limit (targeted `expand` decrypts every record in the scope), and O5-1 an observation. R4-1 and F-I13AR3-A01 are repaired, and R4-2, R4-3 and L-I13AR3-A02 are stated.
2. **Realized results and null envelope.** I produced and ran none. I took the reported results as reported: 146 of 147 tests OK before the fix, the fixed test passing alone, 3 skipped; 28 offline tests; 510 anchor definitions with 0 invalid.
   - **Examined:**
     - the full `b130c75..def7a8c` diff;
     - `Relationships`, `_relationships` and `projection_rows` in targeted mode;
     - `Projection.line`, `assemble`, `get` (`index_calls`, expiry) and `pack`;
     - `delivery.NothingFits`;
     - the new tests, the new and re-anchored mutants, and the revised readings.
   - **Not examined:** live PostgreSQL behavior, timing at scale, the pinned tokenizer, actual mutant kills, and Astra's fourth review in full.
3. **Variants evaluated.** None. For L5-1 I gave a follow-up and an alternative statement, chosen from no results.
4. **Recorded tensions against D1 and D2.**
   - **Where I relied on them:** D4 §10.8, §10.10 and §11.1, and core §5.4 and §6.9. Beneath them are D1 1.22 F-2 and F-3b, and D2 1.11 §2's reference tokens.
   - **What I searched:** I did no new search this round. I relied on my round-one search and on Astra's second-round tension table.
   - **What I could not reach:** native issues and owner conversations.
   - **What I found:** no tension affecting these repairs.
