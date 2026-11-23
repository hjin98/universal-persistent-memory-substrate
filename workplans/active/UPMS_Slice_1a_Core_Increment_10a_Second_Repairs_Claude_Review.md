# UPMS Slice 1a-core Increment 10a Second Repairs Review (Claude)

## 1. Reviewer, harness and date

- **Reviewer:** Claude, Anthropic family. Model Opus 5.5 (`claude-opus-5-5`). I am the "(Claude)" reviewer, outside Sol's family.
- **Harness:** Claude Code (Agent SDK subagent).
- **Date:** 24 November 2026.
- **Mode:** read-only.
  - I wrote, created, renamed and deleted no repository file.
  - I ran no tests and no git command that changes state. I used only `sha256sum`, `grep`, `sed`, `git log` and `git diff`.
  - I left `src/` and `tests/` untouched.
- **Subject:** the second-repair commit `9b0c11f`, which follows `7c33ac6`, plus request commit `396168f`. This is a delta review.

## 2. Files and hashes checked

The request `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10a_Second_Repairs.md` hashes to `ed1ad61cfd9f9c9d5f6ce1c65c5bf4128ae1f89cc832bdb8e7caa6b065250e83`. Every file below matches the request's §2 table.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10a_Repairs.md` | `024873261b435d08f780d28d8b4d4828943262689b1a879fc64ca2f64e938153` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10a_Repairs_Claude_Review.md` | `8ccc68fa2434379483637f8005bfc50c28ae3f34b885696d2f5412c3e0d71d41` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10a_Repairs_Astra_Review.md` | `22fec2123030841d569141dd4fc32dc82d385c3a21e31679ba09c63c66efda08` |
| `.dev/runs/s10ar2/brief.md` | `71f6e67a2f48509d850cb228d460f9d4c00d643e1d5ff4c640122370fd5d28e7` |
| `.dev/runs/s10ar2/report.md` | `678a97939e733408fa08723eeaa9938cefacd6deaf25f7c44582590ec90c2fca` |
| `src/upms/README.md` | `a83227a3c7f21866a22770461d6aa3a63453df424ab2c4f7c687511876c99e06` |
| `src/upms/index.py` | `5b44571a12c1e3bcfeef83e3c596a87eb540bf9281aabf58952254c958fa0804` |
| `src/upms/e2.py` | `f1530ea70d53563da2b2762c26d0e70b02e4979fb4e2870755edc4fa7a04f465` |
| `src/upms/index_reference.py` | `ca9d249e1a0fb808257680cda7f4f411d4a1162987ba7dc95e55c18cbe6ddfd7` |
| `src/upms/reads.py` | `22acb3a2406b4cf59b8b486cb350f6aa8b089d3d0c6ac7d8ade77275ea48abd0` |
| `src/upms/db/migrations/0010_rendering_extent.sql` | `51cb0a53663ac5f21ac74d91ffd9b8c01fa3f3c75d5d7cf3b0438cffda61d52c` |
| `src/upms/capture.py` | `3b54c2f1c6f3d8f2f6129a0cc6052e2853126cb7b4d05390545fe402018707c3` |
| `src/upms/lexical.py` | `66a7f60f8ed03950d3bf9a142252d7acdc639005691e91f352dc6a5f72f3462b` |
| `src/upms/eq.py` | `661ea8c9744752d178b0acbd11bc1e53cd5dfa1cbf0e78ed2e3dcbaae9041880` |
| `src/upms/index_jobs.py` | `45ac527369e4944d51e6815d6f7dbe327dcdda80fd7e75fd807cc610a85a1a9a` |
| `src/upms/daemon.py` | `a18e5c669d4beeaef9b6dca257795964c624747c5eae87224ac7841200521b28` |
| `src/upms/mcp.py` | `cdc0596d3793e78518a026e1e5ba2348d6cdcc6336c5b55c32a8705c2d4d6599` |
| `tests/test_index_e2.py` | `3646334685678cd9edbd01fd8a92e43c8312b4b7a3f3c16fed5a91faf64c92ae` |
| `tests/review_mutants.py` | `5ebc5c50fd94152fdac8cba7a1bf7f99b73b37cf8b793797f57fd5e0886ba7b7` |
| `tests/README.md` | `e6c22417b1f731f350894df7ca77fe7ae236e235e8fcfb236458497abd6e95ad` |

`tests/review_mutants_result_increment_10a_repair2.md` was not yet available to me, so I have seen no mutant outcomes.

## 3. SERIOUS CHALLENGE

None new. SC-I10AC-01 (the `via` values for declarations and tags) stays with the owner for D4 0.52.

## 4. Disposition of my second-review findings

### F-I10AC2-01 (blocking): repaired

**E1.** `index.py` `_present_renderings` now writes only the rendering's own key, using `rendering_fact_without_ranges`: `via: rendering_insertion`, `representation: rendering`, empty ranges, interpretation/unconfirmed, citing the original span. It does so only when the citation is not already in `out.matches`. `original_fact` is produced only for original spans whose own evaluation returned a hit (`index.py:442`). No `rendering_revision` field remains anywhere.

**E2.** The final fallback in `e2.py` writes `matches[ref] = [rendering_fact_without_ranges(span)]` under the rendering's key. A lexical leaf no longer exports E1's empty-range rendering facts into a formula (`if route.matches[ref]`), so the complete formula decides.

**Answers to the request's §3 item 1:**
- **Can a plan still produce an original fact for an original span that does not satisfy it?** No, in E1, E2 or mixed plans. An original span reaches `matches` only through its own evaluation.
- **Can a satisfied rendering become absence?** No.
  - E1: a satisfied rendering is matched, or falls back, unless its satisfied original is already matched. `Execution.absence` also requires `not self.satisfied`.
  - E2: the fallback covers every true rendering without facts.
- **Can one satisfaction be reported twice?** No. The fallback is skipped when the original is matched.
  - Copied hits are still removed against the plan-level copied set (E1) or the same-kind, same-value original extraction (E2).
  - The original and the rendering are both reported only when the rendering has a genuine insertion witness of its own, for example `Or(Bob, fixed)`. That is two satisfactions, not one.
- **The tests** now expect the rendering key for:
  - `Not(Term("fixed"))`;
  - both mixed counterexamples, `And(issue:#123, Not("fixed it"))` and `And(Not(fixed), issue:#123)`;
  - the case of an original outside the evaluated population.
- **The mutants.** `c10a_fallback_claims_original_match` asserts the former false attribution, and the two fallback mutants are re-aimed correctly.
- **The oracle** (`index_reference.match` and `exact`) implements the same rule with its own structure: a `citations` map, then rendering keys added only when the citation is unmatched. It is independent in mechanism. The rule is shared by design, and I find it correct.

### F-I10AC2-02 (minor, migration 10): repaired

- The `UPDATE` is gone. A `DO` block raises `check_violation` if any rendering's record lacks a class of its source, naming the rebuild-and-re-add path.
- **Can the guard refuse a fresh installation?** No. `canonical.rendering` is empty there, so `EXISTS` is false.
- **Can it pass over incomplete provenance?** It checks the rendering record itself, which is the only canonical row the old code got wrong. Descendants could inherit stale classes only through a release of a rendering. At migration 9 no surface released a rendering: `expand` refused non-event kinds and no search operation exists. So no descendant can carry the stale union, and the guard is sufficient.
- The E2 readiness invalidation runs after the guard in the same migration. The test checks the atomic refusal: version 10 is not recorded and readiness is kept.

### Other observations from my second review

- **O2-1 (oracle independence):** addressed, as in §4 above.
- **O2-2 (`via` for declarations):** I-102 now requires increment 11 to state the declaring revision. That is acceptable for now.
- **O2-3 (stored M marker):** superseded by the `expand` change, assessed in F-I10AC3-01.
- **O2-4 (`"a.C:\x"`):** pinned in I-101 and its fixture.
- **O2-5 (mutant rebindings):** unchanged.

## 5. New findings

### F-I10AC3-01: Major, blocking. The widened `expand` serves a rendering's text without its original and without marking its insertions

**Location.**
- `src/upms/reads.py`, `target` (around lines 98–129): `r.kind IN ('event', 'rendering')` and `rendering_source`.
- `memory_result` (around lines 210–213): `via="rendering_insertion"`, `representation: rendering`.
- `expand`'s `parts` (around lines 297–310): the header adds "interpretation, unconfirmed; original record … span …".

**Authority.**
- **What D4 allows.** Against D4 §10.8 and §12 the widening is admissible:
  - `expand` returns "the whole revision … under current eligibility";
  - authorization goes through `authz.require`, whose `_rendering_blocked` checks that the source and links are readable and checks `rendering.inactive` (corrections, redactions, supersession, `redaction_of`);
  - tombstones are checked on both the rendering and the source;
  - containment comes through `require`;
  - release recording and send-owner handling go through the existing §13 path.
- **What D1 forbids.** Accepted D1 1.22 Definition 16.10 says a rendering is an edit "in which every insertion is marked as added and carries a link and its basis … A rendering is shown with its original." Annex R7.3 stores it as "marked insertions". RT7 says "Interpretations never replace text".
- **How the read falls short.** The E1 and E2 route facts already meet D1: they carry `text` (the original), `rendered_text` and `insertion_ranges`. This new targeted read returns only the rendered bytes, with:
  - no original text;
  - no insertion ranges or marks;
  - no link or basis.

**Counterexample.**
1. The original E is "He fixed it yesterday.".
2. An agent adds a rendering R with one insertion, `"Bob Lee: "` at offset 0.
3. `upms_expand(revision=R)` returns the memory text "Bob Lee: He fixed it yesterday." under a header saying only "interpretation, unconfirmed; original record E span 0".
4. The agent cannot tell which words are the author's interpretation and which are recorded text, and the original is not shown.

**A second, smaller defect.** For this identifier read, `via: rendering_insertion` is not truthful: no route matched inserted text. The enumeration has no better value, which is another reason not to serve renderings here.

**Bounded repair.** Either of:
- **(a) Revert the widening (smallest).** Restore `r.kind = 'event'` in `reads.target` and drop the `rendering_source` branches in `memory_result` and `parts`. State in I-99 and I-100 that the union span-class rule applies to the lexical and E2 surfaces, and that renderings are not served by `expand` in this slice. `get_evidence`, the specified surface for renderings in D4 §10.8, is not built yet. Re-aim or drop `c10a_expand_rendering_keeps_scalar_class`. This is the alternative Astra's F-I10AR-03 already offered.
- **(b) Serve renderings fully.** Keep the widening, but serve the rendering with its original span text, its `insertion_ranges` with each insertion's link and basis, and marked insertions in the text rendering. Add tests for each.

A delta check of either would suffice.

**Why this blocks and is not a limit.** A limit cannot waive an accepted D1 definition. The widening also exceeds what F-I10AR-03 asked for.

### Observation

- **O3-1:** when the original lies outside the evaluated population (the `snapshot.spans = (spans[1],)` fixture), the fallback labels a satisfaction entirely through copied text `via: rendering_insertion`. That overstates insertion-dependence. It is stated in I-103 and is the only value in the enumeration for the rendering representation, so it is acceptable for now.

## 6. Disposition of the revised readings

- **I-99:** not accepted as written while F-I10AC3-01 stands ("… and in targeted `expand`"). Otherwise accepted.
- **I-100:** accepted, except its sentence "Targeted `expand` can read either revision by identity …" (F-I10AC3-01).
- **I-101:** accepted.
- **I-102:** accepted, as the interim mapping with the increment-11 obligation.
- **I-103:** accepted. The fallback rule as now stated is sound.
- **I-104:** accepted. The migration guard reading is sound.

## Decision: NO-PASS for increment 10a within its stated scope

The decision rests on F-I10AC3-01's concrete counterexample: `upms_expand` of a rendering returns interpretation text with unmarked insertions and without its original, contrary to D1 Definition 16.10. The repair is a one-line revert of the widening, with its reading and mutant adjustments. The alternative is a full presentation of the rendering with its original.

**Checked and found sound in this delta:**
- the repaired fallback in E1, E2 and the oracle (§4);
- the mixed and lexical counterexamples, and the original-outside-population fixture;
- the re-aimed and new mutants (`c10a_fallback_claims_original_match`, `c10a_migration_ignores_incomplete_provenance`, `c10a_expand_rendering_keeps_scalar_class`);
- migration 10's guard and readiness invalidation;
- regression in `index.py`, where the rendering branch now runs only on a non-empty `answer`, and `answer == ()` becomes `None` before the fallback;
- the `e2.py` leaf-fact filter;
- `index_reference`;
- `reads.target`'s other caller, `capture.add_rendering`, which still refuses rendering sources because `Edit.authorize` requires `kind = 'event'` first.

Any PASS also remains conditional on every mutant in `tests/review_mutants_result_increment_10a_repair2.md` being killed by its intended test. I have not seen that file.

## Closing answers

- **Material findings:**
  - one blocking finding, F-I10AC3-01;
  - one observation, O3-1;
  - both second-round findings repaired;
  - no new SERIOUS CHALLENGE.
- **Realized results and null envelope:**
  - I reviewed the reported suite, Unix-run and mutant claims only as documentary claims. I ran nothing and produced no realized results in this round.
  - **Not examined:** live PostgreSQL behaviour, migration execution, the socket transport, the actual `expand` output bytes, release races, and increment-10b surfaces.
- **Variants evaluated:** none.
- **Recorded tensions against the relied-on D1 and D2 authority:**
  - **Searched:** D1 1.22 Definition 16.10 and F-43, with RT7 and RT13; D2 1.11 §§3–4; D4 0.51 §10.8 and §§12–13 for `expand` and rendering presentation; both second-round reviews, including Astra's F-I10AR-03 and its offered alternative.
  - **Found:** no recorded tension with D1 or D2. F-I10AC3-01 is an implementation deviation from D1 Definition 16.10, not evidence against it.
  - **Could not reach:** remote issue trackers, private channels, and anything outside the repository.
