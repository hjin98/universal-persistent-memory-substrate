# UPMS Slice 1a-core Increment 10a Third Repairs Review (Claude)

## 1. Reviewer, harness and date

- **Reviewer:** Claude, Anthropic family. Model Opus 5.5 (`claude-opus-5-5`). I am the "(Claude)" reviewer, outside Sol's family.
- **Harness:** Claude Code (Agent SDK subagent).
- **Date:** 24 November 2026.
- **Mode:** read-only.
  - I wrote, created, renamed and deleted no repository file.
  - I ran no tests and no git command that changes state. I used only `sha256sum`, `grep`, `git log`, `git show` and `git diff`.
  - I left `src/` and `tests/` untouched.
- **Subject:** the third-repair commit `1b8f316`, which follows `97acecd`, plus request commit `b8812c8`. This is a delta review.

## 2. Files and hashes checked

The request `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10a_Third_Repairs.md` hashes to `59a0b6c018d7b3e9eadc6d7e45f68a93ef56d10240519707a9ed80a5d1fd2516`. Every file below matches the request's §2 table.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10a_Second_Repairs.md` | `ed1ad61cfd9f9c9d5f6ce1c65c5bf4128ae1f89cc832bdb8e7caa6b065250e83` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10a_Second_Repairs_Claude_Review.md` | `633f38dabd3153138af4b14463c8bcc926e2067dd7b087af2535961e470eacb8` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10a_Second_Repairs_Astra_Review.md` | `3c7379ecdc8b1d99f3f8b20302e4bcb4568e66c77c5c35a1e3ad17fd29a1210c` |
| `.dev/runs/s10ar3/brief.md` | `27b88e96df6cf40b2ef31cc0a818008798e8fec13c6409a419eca832895796cc` |
| `.dev/runs/s10ar3/report.md` | `e1b858de228b1f68124bfd5a93a6b7d86fb4f214974ced99269982996cf05484` |
| `src/upms/README.md` | `e7b19a70d153eb3c58ae3a5511e212730d5b7b8799aa1964c0716e3522a42a37` |
| `src/upms/reads.py` | `338efa7a84cd1123402b9efe7b802c3bddf57fe8387b66e4ccea4596cbbc5a65` |
| `src/upms/index.py` | `5b44571a12c1e3bcfeef83e3c596a87eb540bf9281aabf58952254c958fa0804` |
| `src/upms/e2.py` | `f1530ea70d53563da2b2762c26d0e70b02e4979fb4e2870755edc4fa7a04f465` |
| `src/upms/index_reference.py` | `ca9d249e1a0fb808257680cda7f4f411d4a1162987ba7dc95e55c18cbe6ddfd7` |
| `src/upms/db/migrations/0010_rendering_extent.sql` | `51cb0a53663ac5f21ac74d91ffd9b8c01fa3f3c75d5d7cf3b0438cffda61d52c` |
| `tests/test_index_e2.py` | `c3c88c25ff5ea2a3fb0a4c31428b7aada4ea000013ddc3875aaa81f3c99cb8f8` |
| `tests/review_mutants.py` | `d493009ecb69ac0c0f714a4e8960103910a53955c5a8d70165c8017acdd87e02` |
| `tests/README.md` | `bc62b0883f54ce2c1c60ae65551ab1445c30586c3b98db86c166068c3d5debf1` |

`tests/review_mutants_result_increment_10a_repair3.md` did not exist yet, so I have seen no mutant outcomes.

## 3. SERIOUS CHALLENGE

None new. SC-I10AC-01, the `via` values, stays with the owner for D4 0.52.

## 4. Disposition of my third-review findings

### F-I10AC3-01 (blocking): repaired, by option (a)

**The revert is exact.**
- `git show e75e98a:src/upms/reads.py | sha256sum` gives `338efa7a…c5a65`, identical to the current file.
- `git diff e75e98a 1b8f316 -- src/upms/reads.py` is empty.
- The file also equals the first-round hash.
- `reads.target` again carries `AND r.kind = 'event'`, which occurs exactly once. So `expand` refuses a rendering with the same indistinguishable `not_found_or_unauthorized` as any absent or unreadable revision.
- `capture.add_rendering`, the other caller of `reads.target`, is unaffected: `Edit.authorize` already required `kind = 'event'` for the source.

**No surface now presents a rendering's text without its original.** I searched every place rendering text reaches a result:

| Surface | What it carries |
| --- | --- |
| E1 rendering route fact (`index.py:419-423`) | `text` (the original), `rendered_text` and `insertion_ranges` |
| E2 rendering fact (`e2.py:128`) | the same three, plus `span_classes` |
| Witnessless fallback fact (`index.rendering_fact_without_ranges`) | identities, the citation and labels only; no text at all |
| `add_rendering` acknowledgement | no text (size-only) |
| `expand` | refuses renderings |

No other read surface exists in 10a.

The `via: rendering_insertion` value on an identifier read is moot, since that read is withdrawn.

### O3-1: unchanged and accepted as stated

The fallback's `via: rendering_insertion` when the original lies outside the evaluated population remains as I-103 states it.

## 5. New findings

**None blocking.**

### O4-1: an observation for increment 11

`rendering_fact_without_ranges` carries no `text`, `rendered_text` or `insertion_ranges`. That is harmless in 10a, where no `MemoryResult` is serialized for search.

But when increment 11 renders search items, any excerpt it shows for such a fallback item must come with the original and the marked insertions (D1 Definition 16.10). Otherwise it must show no rendering text at all. I-100 already scopes 10a's presentation to the route facts. Increment 11 should carry this obligation, and the `get_evidence` deferral recorded in `src/upms/README.md`'s "owed by later increments" list is consistent with it.

### The new test

`RenderingExpansion.test_T163_expand_refuses_readable_rendering_like_unreadable_revision` discriminates the refusal:
- It first asserts that the rendering is readable (`authz.readable` true) and that the comparison event is unreadable, through an `embargo` tag.
- It then requires both `expand` responses to have no result, no content and no send right.
- It requires their envelopes to be equal apart from release identity and size, with the error `not_found_or_unauthorized`.

### The new mutant

`c10a_expand_serves_rendering` restores `r.kind IN ('event', 'rendering')`. Its anchor occurs exactly once.
- Under the mutant, the reverted `memory_result` would serve the rendered text as an ordinary event item, so `content` would not be `None` and the test would fail.
- A kill therefore shows that renderings are not served.
- It replaces the retired scalar-class mutant correctly. The lexical span-class claim stays guarded by `c10a_rendering_span_keeps_scalar_class` through `test_T163_inherits_copied_R_without_prior_release`.

### Regression

- The removed test lines were only the round-two `expand` assertions. The remaining T163 class test still checks the record classes `[M, R]` and that no content release occurred.
- `tests/README.md` rows and the mutant definitions are consistent with the tree.
- `index.py`, `e2.py`, `index_reference.py` and migration 10 are unchanged since my third review; their hashes match.

## 6. Disposition of the revised readings I-99 and I-100

- **I-99:** accepted. It now limits the record-union span-class rule to the lexical and E2 surfaces, which is true. The stored `M` scalar remains recorded.
- **I-100:** accepted. Two statements are true of the code:
  - "In this slice `expand` serves event revisions";
  - "the only presentation of rendering text alongside its original is in route facts".

  The `get_evidence` deferral is recorded as owed by a later increment.

## Decision: PASS for increment 10a within its stated scope, conditional on the mutants

**Across the four rounds I checked:**
- **Renderings:**
  - insertion-only edits, link and basis, UTF-8 boundaries, readability and retirement of dependencies;
  - declarations, model-derived classes including the copied source's classes, and exposure and `renders` edges;
  - encrypted storage, and a size-only acknowledgement that echoes nothing.
- **E1's rendering representation:**
  - a separate keyed domain;
  - copied-match deduplication at plan level, and split-word hits;
  - citation of the original span with interpretation labels;
  - a fallback that never attributes a rendering-only satisfaction to the original.
- **Rule extraction, version 1:** its six families with byte ranges and version, linear recognizers with a 4,096-byte cap, and its pinned spellings.
- **E2:**
  - keyed and encrypted values, with no plaintext;
  - whole-rendering truth;
  - negation normal form and three-valued combination, so double negation and De Morgan forms agree;
  - unprocessed spans stay unknown, and a wrong or missing key is reported unavailable;
  - atomic publication and rebuild, and the interim `via` mapping within the accepted enumeration;
  - an independent oracle.
- **F1-man and S-1:**
  - the manifest commits before worker input;
  - outputs carry M plus input classes and the union of input tags;
  - the worker gets only minimal fields and narrow grants.
- **Migration 10:** a fail-closed provenance guard plus E2 readiness invalidation.
- **The split:** 10a against 10b, as first reviewed.

**Limits that remain:**
- the per-segment tag check (I-104);
- the extractor's recorded precision and recall behaviour (I-101);
- O3-1 and O4-1;
- SC-I10AC-01 with the owner;
- SC-I9-01 and SC-I9-02 unchanged.

No case closes at this increment.

**The condition.** This PASS is conditional on every mutant in `tests/review_mutants_result_increment_10a_repair3.md` being killed by its intended test. Any other outcome reopens this review. I have not seen that file.

## Closing answers

- **Material findings:** none in this round. F-I10AC3-01 is repaired, and O4-1 is an observation only.
- **Realized results and null envelope:**
  - I reviewed the reported suite, Unix-run and mutant claims only as documentary claims, and ran nothing this round.
  - **Not examined:** live PostgreSQL behaviour, the actual `expand` refusal bytes, mutant outcomes, and increment-10b surfaces.
- **Variants evaluated:** none.
- **Recorded tensions against the relied-on D1 and D2 authority:**
  - **Searched:** D1 1.22 Definition 16.10, with RT7 and RT13, against every presentation site of rendering text in `src/upms/`; D4 0.51 §10.8 for the `get_evidence` deferral; both third-round reviews.
  - **Found:** no recorded tension with D1 or D2.
  - **Could not reach:** anything outside the repository.
