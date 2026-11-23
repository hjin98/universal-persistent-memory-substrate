# UPMS Slice 1a-core Increment 13a Second Repairs Review (Claude)

## 1. Reviewer, harness and date

- **Reviewer:** Claude, Anthropic family, Opus 5.5 (`claude-opus-5-5`). I am the "(Claude)" reviewer of the request's §4, and I am independent of Sol (OpenAI), who made every repair in this round. Claude changed nothing in this round.
- **Harness:** Claude Code (Claude Agent SDK), as a read-only subagent. I used file reads, grep, `sha256sum` and read-only `git -C .dev/wt13` (`log`, `status`, `diff f7099b0 231401b`). I wrote no files and ran no tests or programs that write.
- **Date:** 23 November 2026.
- **Astra's second review:** read with the coordinator's permission, for findings F-I13AR-A01 to A03.
- **Correction to my own second review:** it missed what Astra found as F-I13AR-A01. I checked that the round-two fallback did bounded work, but not that it kept the lines' meaning: it reduced each line to `kind`, `status` and `availability`. My round-two PASS was wrong on that point.

## 2. Files and hashes checked

Every hash below matches the request's table. The worktree is at `231401b`, whose parent is `f7099b0`, and `git status --short` is empty. I reviewed the full `f7099b0..231401b` diff: 9 files, +417 −98.

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13a_Second_Repairs.md` | `952b67a28d5eb1818cdbc1d625dd352cf1a9c85a93f399b65cad81d2b4972774` |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13a_Repairs.md` | `4c7cf70e44a9c49278d4fd34d01c8e21c6d3d97abfe9573f90e0e9109d76431a` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Repairs_Claude_Review.md` | `b2443db7ddce096d1a3670bbb2997a8b0f94587c13d43a669d4a813a147d5fa1` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Repairs_Astra_Review.md` | `a139b560e55c38ef2f25bfec941567ae1ae50e24a90988d731b0c6eb0c336256` |
| `.dev/runs/s13ar2/brief.md` | `32868e580921847c224a012c9dd69a1b1c1552cb134e559671b60ea1a3753d44` |
| `.dev/runs/s13ar2/report.md` | `b3e367c950978a448d34923b2684589c1af09ebbb3469001e2c81e14468dd192` |
| `.dev/wt13/src/upms/README.md` | `e1b4090e0d51ef3d4a49c21bf109c1de806fe52fd05784b165c9b41b2d4c9208` |
| `.dev/wt13/src/upms/coordination.py` | `5e91196b5d681763fa84370e2b8f8699ab30b63146b2e228467704d39a65ead1` |
| `.dev/wt13/src/upms/mcp.py` | `207ea65feed436266b5c0f58274630b1ba34124cbe84778ce7e336e2e6db54ee` |
| `.dev/wt13/src/upms/overview.py` | `0519c7fb71a305717fc4e095b183a8f7282d4cfd80dd46163d4bcf02ccc88f86` |
| `.dev/wt13/src/upms/reads.py` | `2b5a88b789abf1de65f4ff4f1f131baa302ca3c9c5aafa467f5a4f736b1122ce` |
| `.dev/wt13/tests/README.md` | `bfaa4b5a4b90bf9148bec62b4079ee35b906d203baa14a5db14de05369c12c12` |
| `.dev/wt13/tests/review_mutants.py` | `f3a4af455fe0147a04c3251136d43d83061341d274738715cc21547ee86691cb` |
| `.dev/wt13/tests/test_coordination.py` | `b03ae5ce64faa09594233e382575191c4370a2370c18f756ce628e4a863f5bb5` |
| `.dev/wt13/tests/test_overview.py` | `f74b8fc0f2b0414a14328a1c8c4340a96c1f7a87aeb640976877c3ada636246a` |
| `.dev/wt13/src/upms/daemon.py` | `f414921299eef9c45b2724203f9e10d776b51d1832b259a888845ffbd390172e` |
| `.dev/wt13/src/upms/checkpoint.py` | `a616a4dfb55a800e1a10a7d014f25d1b3c1d486f9c56513b95565bdbc33572bc` |
| `.dev/wt13/src/upms/refsize.py` | `6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05` |

## 3. SERIOUS CHALLENGE

None. SC-I13A-A01 stays open with the owner, as I-120 records it.

## 4. Disposition of my second-review findings (and of Astra's that the repairs answer)

### N-1 (top-level `anyOf`): repaired

- **Repair:** `upms_record_coordination`'s schema has no top-level combinator. Its description says "Writes require declarations", and the daemon still enforces them.
- **Test:** `test_MCP_lists_all_13a_routes…` asserts that none of `anyOf`, `oneOf` or `allOf` is present, and checks the description.
- **Mutant:** `c13a_r2_schema_top_level_combinator`.
- **Count:** 1,970 stand-in tokens. The pinned-tokenizer count remains an integration check (I-121).

### N-2 (wall-time bound): repaired

- **One deadline:** it is now set once in `overview.get` (`overview.py`, at the start of `get`) and shared by every reassembly. A retry after expiry goes straight to the fallback. Test `test_R2_release_reassembly_does_not_restart_deadline` asserts a single `assemble`; mutant `c13a_r2_new_deadline_on_retry`.
- **Single-item work is bounded:**
  - coordination values in the hub are capped at 240 UTF-8 bytes;
  - each page part is capped at 65,536 characters before tokenization (`page` returns `None`, and `fit_page` treats `None` as not fitting);
  - fingerprints take checked chunks of 1,024 characters;
  - checkpoint documents over 2,048 characters, or over 64 dependencies, are omitted with a marker.
- **Tests and mutants:** the 180-record population test and the long-serialization test discriminate these caps, with mutants `c13a_r2_unbounded_page_tokenization` and `c13a_r2_whole_fingerprint_piece`.
- **Side effect:** the value cap also reaches explicit `expand`. That is R3-1 below, which is blocking.

### N-3 and Astra's A02 (conflicts under payload loss): repaired

- **Repair:** `ProjectedRecord` keeps `key_id` and `key_revision` apart from the decrypted `key` and `value`. `_relationships` includes every open row:
  - ownership conflicts come from `key_id` alone;
  - a value-dependent pair with a missing value is marked `state: "unknown: payload unavailable"`;
  - duplicate cues still need both keys.
- **Explicit `expand`** of an unavailable record now returns its locator, no longer an error.
- **Test:** `test_R2_unavailable_same_key_conflicts_in_hub_and_explicit_expand` covers both kinds, both lines, and both the hub and `expand`.
- **Mutants:** `c13a_r2_drop_unavailable_relationship_rows` and `c13a_r2_missing_value_is_conflict`.
- **Residual:** one label is still lost under payload loss (R3-2).

### O-4: repaired

I-120 now states that a session with write but no read cannot record coordination in this slice.

### Astra's A01 (the fallback strips qualifications): repaired

- **Repair:** `partial_page` keeps whole lines and packs them at `index`. The ordinary index projection carries:
  - the decision's `status` and `labels`;
  - `conflicts` with `conflicts_omitted` and `unknown_conflicts_omitted`;
  - `possible_duplicate_key` with its omission count;
  - `completion` (including "claimed fulfilled by ⟨author⟩"), `overdue` and `availability`.
- **Size filter:** a line with more than 8 sources, or with large tags, is omitted as a unit.
- **Counts:** `counts.omitted = enumerated − returned`. The total is exact when enumeration completed, and `null` together with `enumerated` when it did not.
- **No partial relationships:** `projection_rows` yields a line only after `_relationships` and the unauthorized-action pass have both finished, so no line can carry a partially computed relationship. Nothing is recomputed after expiry.
- **Tests:**
  - `test_R2_expires_after_assembling_a_labelled_decision_and_conflicts` checks a reported outcome decision with its withdrawal and route labels, and an ownership conflict;
  - `test_R2_fallback_keeps_qualifications_or_counts_omission` checks claimed fulfilment and an omitted, counted oversized line.
- **Mutant:** `c13a_r2_fallback_strips_qualifications`.

**My answers to the request's §3 item 2:**
- **Can a retained line lack a mandatory qualification?** Only through R3-2, which affects ordinary reads equally.
- **Can an omission go uncounted?** No. Lines omitted by the filter, lines beyond 8, and the unknown remainder of an unfinished enumeration are all counted or marked.

### Astra's A03 (whole-line work): repaired

**Can a cap hide a conflict without its count?** No:
- `Relationships.conflict` keeps 8 entries and counts the rest, with unauthorized-action conflicts counted under the same cap;
- duplicate cues are capped at 8 with a count;
- displayed sources are capped at 8 with `sources_omitted`.

**Can a single uninterrupted operation still grow with the population?** I found none in assembly:
- the pair loop checks once per pair;
- `Line.public` and `Projection.line` check once per source;
- serialization checks every 32 parts and raises past 65,536 characters;
- the fingerprint checks every 1,024 characters;
- tokenizer input is bounded by 65,536 characters;
- `json.loads` and decryption are bounded per item by the capture limits;
- SQL is bounded by the remaining-time statement timeout.

**What remains is not population-sized.** Release-time rechecks run outside the deadline, but they are bounded by the page bound times 64 dependencies per line. This sits within F-I13aC-04's stated cost limit.

## 5. New findings

### R3-1. Medium, **blocking**. Explicit `expand` now truncates every coordination value to 240 bytes, and no 13a surface returns the whole value.

**Location:**
- `coordination.py:733-738`: the 240-byte excerpt is applied in `projection_rows` whether or not `revision` is set.
- `overview.py:310`: the targeted path serves only `("index", "excerpt")`, so a request for `detail: "full"` is answered with `excerpt`.

**Authority:**
- D4 §10.8: `expand` at `full` returns "The whole revision".
- D4 §19's procedure: "`upms_expand` the exact source before relying on a remembered fact".
- D4 §10.10: a cut result must give a continuation, "never silent truncation". Here the cut is flagged, but nothing can continue it.

**Counterexample:**
1. Record an `interface_agreement` whose value is 1,000 bytes.
2. Send `upms_expand{revision, detail: "full"}`.
3. The answer is `excerpt`, with a 240-byte `value`, `value_truncated: true` and no continuation. The CLI `upms overview` is the same.
4. In round two, the excerpt carried the whole value, so the `full`-to-`excerpt` downgrade lost nothing. Now the remaining 760 bytes cannot be read through any 13a surface. Search and history come only in increments 11 and 13b.

**This is a regression of this round, and the test fixes it in place.** `test_R2_excerpt_limits_value_but_conflicts_compare_originals` asserts the truncated value through `self.line()`, which calls `expand`. N-2 asked for a cap on **hub** excerpt values, "as event and checkpoint excerpts already are", and events keep their full text through `expand`.

**Bounded repair:**
- Apply `VALUE_EXCERPT_BYTES` only to hub assembly (`revision is None`).
- For a targeted `expand`, return the whole value. The relationship caps still apply, since those are the population term. A value too large for the content bound gets `budget_limited` with `next_calls`, as before, or a value continuation.
- Serve `full` for coordination `expand`, or state in I-119 why `excerpt` is the whole record.
- Change the test so that the hub truncates and `expand` returns the original. Add a mutant that truncates in `expand`.

### R3-2. Low to medium; non-blocking (repair with 13b, before increment 16). Under payload loss, a decision loses its "cites an interpretation" label.

- **Location:** `coordination.py`, `_decision_labels`. The guard `document is not None and document["interpretation_basis"]` depends on the interpretation flag stored only in the sealed document.
- **Counterexample:**
  1. A `reported` decision cites a rendering.
  2. Its unit key is retired, as the F-03 fixture does.
  3. The line carries `availability: payload_unavailable` and a `decision` of `{status: "reported", labels: [...]}`, but without "cites an interpretation" and without any marker that the label's state is unknown.
- **Why it matters:** DEC-1 names "the interpretation-basis label omitted on reported decisions" as a failure. The fact is computable without the payload, since `basis_records` is canonical and plain, and `record.kind = 'rendering'` is what `_basis` used at commit.
- **Mitigation:** the line is flagged unavailable, so this is narrow.
- **Bounded repair:** derive the label from the canonical basis kinds (this keeps the eligibility rule for basis records the reader cannot read), or emit "interpretation basis unknown: payload unavailable". Add a test.

### R3-3. Low; observation. The 64-dependency cap understates a line's `tags` and `source_classes` unions.

- **Location:** `overview.py`, `Projection.line`. Sources beyond `LINE_DEPENDENCY_LIMIT` are dropped before `Line.public` computes the unions.
- **Reach:** only `Change` lines for a commit with more than 64 visible references. Every dropped source was eligibility-checked, so nothing is disclosed. The shown union is incomplete, but `sources_omitted` flags the omission.
- **Repair:** accumulate tags and classes over all references while capping identities, or state this in I-118.

**Regression check (§3 item 4).** I found nothing else.
- `reads.fit_page` handles `None` pages, including the terminal-page branch.
- Every new `_render` raise is caught (in `page`, and in `checkpoints`).
- Without `render`, `overview.py` has no remaining call to it.
- Taking only the first witness of a withdrawn basis bounds sources without changing the existential label, and the ordered query keeps it deterministic.
- The unauthorized-action conflicts now go through the capped accumulator.
- Value comparison still uses the full original values, which the test with equal excerpts discriminates.
- The ten `c13a_r2_` mutants and the six re-anchored inherited ones each target the intended assertion. I found no new anchor that names a second occurrence.
- **Missing mutants:** for the 64-dependency cap and the checkpoint excerpt cap.

## 6. Disposition of the revised readings

| Reading | Disposition |
| --- | --- |
| I-118 | **Accepted, with R3-1:** the value cap must be stated as hub-only. Add R3-3. The caps, the shared deadline, the omission counts, the fallback's qualifications and unknown conflict states are accurately stated. |
| I-120 | **Accepted.** O-4 is added. |
| I-121 | **Accepted.** No combinator; the pinned count remains an integration check. |
| I-113, I-115, I-116, I-117, I-119 | **Unchanged in this round and stand.** I-119 needs R3-1's statement about the layer served by coordination `expand`. |

## Decision

**NO-PASS for increment 13a within its stated scope, on R3-1 alone.**

- **Counterexample:** a coordination value over 240 bytes cannot be read whole through `expand` at any layer, contrary to D4 §10.8 and §19. This regression was introduced in this round.
- **Repair:** limit the cap to the hub, as bounded above, with its test and mutant.
- **What I checked:**
  - all four of my round-two findings;
  - Astra's A01 to A03;
  - the fallback's qualification fidelity and omission accounting;
  - every cap for an uncounted omission;
  - every assembly loop and single operation for population-sized uninterrupted work;
  - the four changed source files and the tests for regressions.
- **Status:** apart from R3-1, the second repairs are sound.
- **Any later PASS** stays conditional on the full suite, the Unix run, and every `c13a_` mutant (including `c13a_r1_` and `c13a_r2_`) being killed by its intended test.

## Closing answers

1. **Material findings:**
   - R3-1, blocking (explicit `expand` truncates coordination values);
   - R3-2, non-blocking (the interpretation label is lost under payload loss);
   - R3-3, an observation;
   - a correction to my own second review, which missed Astra's A01.

   N-1 to N-3, O-4, A01, A02 and A03 are repaired.
2. **Realized results and null envelope.** I produced and ran none. I took the reported results as reported: 135 tests OK with 3 skipped; 23 offline tests; 496 anchor definitions with 0 invalid; 90 `c13a_`.
   - **Examined:**
     - the full `f7099b0..231401b` diff;
     - `projection_rows`, `Relationships` and `_relationships`;
     - `Line.public`, `Projection.line` and `checkpoints`;
     - `get`, `build`, `partial_page`, `pack`, `_render` and `_fingerprint_line`;
     - `reads.fit_page`;
     - the MCP schema;
     - the new tests, and the new and re-anchored mutants;
     - the revised readings;
     - Astra's second review, for findings A01 to A03.
   - **Not examined:** live PostgreSQL behavior, real timing and memory, the pinned tokenizer, Codex's schema handling, actual mutant kills, and the release-time cost at pilot size.
3. **Variants evaluated.** None. For R3-1 and R3-2 I gave alternative repairs, chosen from no results.
4. **Recorded tensions against D1 and D2.**
   - **Where I relied on them:** D4 §10.8 and §19, and D-123 and core §6.9 for DEC-1's labels. Beneath them are D1 1.22 F-2 (interpretations as basis) and F-3b, and D2 1.11 §2's reference tokens.
   - **What I searched:** I did no new search this round. I relied on my round-one search, and on Astra's second review's tension table (R64-03, S62-1, SC-TE05, F625-01, F-D122-01), which I read.
   - **What I could not reach:** native issues and owner conversations.
   - **What I found:** no tension affecting these repairs.
