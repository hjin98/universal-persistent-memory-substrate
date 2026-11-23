# UPMS Slice 1a-core Increment 10a Repairs Review (Claude)

## 1. Reviewer, harness and date

- **Reviewer:** Claude, Anthropic family, model Opus 5.5 (`claude-opus-5-5`). I am the "(Claude)" reviewer, from outside Sol's family.
- **Harness:** Claude Code (Agent SDK subagent).
- **Date:** 23 November 2026.
- **Mode:** read-only.
  - I wrote, created, renamed and deleted no repository file.
  - I ran no tests and no git command that changes state. I used only `sha256sum`, `grep`, `sed`, `git log`, `git show` and `git diff`.
  - I left `src/` and `tests/` untouched.
  - I ran one timing and behaviour probe: a copy of `src/upms/eq.py`, placed in my scratchpad outside the repository and run with `python -B -I`.
- **Subject:** the repair commit `e75e98a`, which follows `a8c87ff`, plus request commit `f549705`.

## 2. Files and hashes checked

The repairs request `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10a_Repairs.md` hashes to `024873261b435d08f780d28d8b4d4828943262689b1a879fc64ca2f64e938153`. Every file below matches the request's §2 table.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10a.md` | `fdb9c73130bf6630b7b940bed2154c7f51415ec7562a9e959155cf00a5c114d5` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10a_Claude_Review.md` | `b1b7bc710ef1d4f2b9cb947bac11e7371c7161cd0f919d86bf5d992a3f350d9b` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10a_Astra_Review.md` | `5e4313f7d81fbc3432febbb10520ab2c90886f862aece6c7e6beec6acaec2a0b` |
| `.dev/runs/s10ar1/brief.md` | `a3339ad6c1fa5752a41c55df6efb652b8ea588401932b798173c91aeae86b193` |
| `.dev/runs/s10ar1/report.md` | `56aacae4ce7621fe83cc86cd6ddeca77997489d42f40d5c45748792161d9b990` |
| `src/upms/README.md` | `b165205e535f5064a2f3d23e840c3d88b5fa9a523efc6e89e94c3cd74749ee56` |
| `src/upms/db/migrations/0010_rendering_extent.sql` | `f5036d02ddedfc949062386e87c06d31a6b7bbe2059b46a2e9c682545c3ea8eb` |
| `src/upms/e2.py` | `cb8d40d94cc9c405ff4bda38805327122f053b64517d9cbdbf824d4e440cc88d` |
| `src/upms/eq.py` | `661ea8c9744752d178b0acbd11bc1e53cd5dfa1cbf0e78ed2e3dcbaae9041880` |
| `src/upms/index.py` | `1a92bd5262a51fb305bcb75fa96ec989eac1da7fd73815b3f76c4425af5463da` |
| `src/upms/index_reference.py` | `e6fa13dc52ef32084c82749c6f318adb00731a667a49955da9fd94c08e5996e6` |
| `src/upms/index_jobs.py` | `45ac527369e4944d51e6815d6f7dbe327dcdda80fd7e75fd807cc610a85a1a9a` |
| `src/upms/lexical.py` | `66a7f60f8ed03950d3bf9a142252d7acdc639005691e91f352dc6a5f72f3462b` |
| `src/upms/capture.py` | `3b54c2f1c6f3d8f2f6129a0cc6052e2853126cb7b4d05390545fe402018707c3` |
| `src/upms/worker.py` | `19eb0a3858389d3deb63bc6797bd83e4daeaadf3032627f1436598dfb942ce8a` |
| `src/upms/daemon.py` | `a18e5c669d4beeaef9b6dca257795964c624747c5eae87224ac7841200521b28` |
| `src/upms/cli.py` | `b1a93dea7023c7ca73e26aae2ba05731335bd387995dbed0dfc2ed61789f8f8d` |
| `src/upms/restore.py` | `a1b76729e6c6f1e28b5df41c1c5f4509cf86ae3a212d77bf3b88ee5ec24834e9` |
| `src/upms/db/migrate.py` | `c2a974987485a3891350a382bdcb365f6cc8c8ff2ec88dd4f0272857f0dc2c0b` |
| `src/upms/rendering.py` | `40bea02e405dac36736372d78e8a0da3b6eba1edd44c4bc486068e477575ff40` |
| `src/upms/authz.py` | `cf33fbccb7c2e44a2dd822219aaeda19c0695377fbe1ef8276cabebeae8c814c` |
| `src/upms/mcp.py` | `cdc0596d3793e78518a026e1e5ba2348d6cdcc6336c5b55c32a8705c2d4d6599` |
| `src/upms/reads.py` | `338efa7a84cd1123402b9efe7b802c3bddf57fe8387b66e4ccea4596cbbc5a65` |
| `src/upms/analyzer.py` | `4e7b5d06ab201327bd4a953c089e7c6271af5cd71e60351c1db0cf187c462192` |
| `src/upms/db/migrations/0009_rendering_e2.sql` | `821453374c666b8af2d44e26386e4600ee318b9a39cd59558cd1ef9773a04d82` |
| `tests/test_index_e2.py` | `a6a244a65d3724d328e8d66542b1c79168f4cdb443100de355cbd54ebbf0438f` |
| `tests/review_mutants.py` | `d8a133ad76c4b6889406913bb824c8dbd19b8c1379802d95db3cfc79e63561d0` |
| `tests/README.md` | `a2e7818d95f948f482949dfd8b19e2c8ccc32011aa698400e2ab6325b4cebcfe` |
| `tests/test_index.py` | `423c1ee23e748b76902b31f066900a37ab557673bdd0ba5e02f427b5f4abd166` |
| `tests/test_skeleton.py` | `4287403edf73b997f17acb08938ba93bacd678fb00eb34530c2a76580e66b776` |

`tests/review_mutants_result_increment_10a_repair1.md` did not exist yet when I checked, so I have seen no mutant outcomes.

## 3. SERIOUS CHALLENGE

I raise no new SERIOUS CHALLENGE.

SC-I10AC-01, the `via` enumeration for declaration and tag hits, stays open with the owner, as the request states. The interim mapping is assessed under F-I10AC-01's successor finding below and in O2-2.

## 4. Disposition of my first-round findings

- **F-I10AC-01 (blocking): repaired, but one new defect introduced.**
  - **What works.** E2 now records every extraction over the whole rendered text (`e2.py` `sources`, around lines 37–53). Truth comes from any confirmed posting (`_canonical_match` returns `(True, None)` for a copied identifier). Facts are emitted only for insertion-touching or newly recognized identifiers.
  - **Both first-round cases now behave correctly.** `And(Bob, issue:#123)` matches the rendering. `And(Bob, Not(issue:#123))` yields nothing, with `absence` true, which is correct.
  - **Boolean structure.** The negation-normal-form compiler (`e2.compile_plan`) and the three-valued `collect` also repair Astra's F-I10A-01 for the cases tested: double negation and both De Morgan forms.
  - **The oracle.** It was re-implemented by recursive evaluation rather than negation normal form, so it is structurally independent. Both sides, however, implement the brief's citation fallback the same way (`copies` in `index_reference.match` and `exact`). Agreement therefore cannot test that rule, which is the subject of the new finding F-I10AC2-01.
- **F-I10AC-02 (classes): repaired.**
  - `capture.py` adds `target.record_classes` of the `of_revision` before M and the released union.
  - The effective span class is the record union at read time (`lexical.spans`, CASE clause).
  - The stored scalar span class remains `M`, recorded in I-99 (O2-3).
- **F-I10AC-03 (split words): repaired.** The overlap precondition is gone; only "projection not among copied matches" remains (`index.py`, the `confirm` rendering branch). The "fi xed" test exists, and the oracle mirrors the rule.
- **F-I10AC-04 (quadratic recognizers): repaired.**
  - The repair uses possessive quantifiers, run-start lookbehinds for `_PATH`, a run-based URL scheme search, a 4,096-byte candidate cap, and a linear URL-overlap scan.
  - My probe on a scratch copy: 512 KiB to 1.3 MiB adversarial runs (`a.`, `a-`, `1.`, `a/`, `x://`, `a.b/`, backticks, `#1`, `ab-1 `, `1 m/`, `2026-`, `a:/`) and 1 MB URL and scheme runs each finished in 0.09–0.67 s, which is linear.
  - The fixture spellings behave as stated in I-101.
  - One version-1 behaviour change on a non-fixture input: `"a.C:\x"` no longer yields the path `C:\x`, because of the new lookbehind. Version 1 is not yet accepted, so this only needs recording (O2-4).
- **F-I10AC-05 (worker inputs): repaired.** `index_jobs.input_fields` now sends only the insertion offsets and lengths, `[no, domain, value]` for declarations, and the tags. The sealed rendering, the basis, the mention, the context and the marks no longer reach the worker.
- **The observations:**
  - **O-1 and O-7:** stated in I-104 and I-100.
  - **O-3:** pinned in I-101 and its fixtures.
  - **O-5:** `restore.status` reports E1 and E2, and `upms status` with the `op_status` daemon operation is added for the `cli` transmitter only.
  - **O-8:** a nonzero-span fixture (`of_span=1`) and a mutant on the `redaction_of` edge were added.
  - **O-2 (oracle independence):** improved for Boolean evaluation, but see F-I10AC2-01.
  - **O-4 and O-6:** O-4 is unchanged and recorded. O-6 is superseded by the interim `via` mapping.

## 5. New findings

### F-I10AC2-01: Major, blocking. The citation fallback reports a rendering-only satisfaction as an exact original-text match of an original span that does not satisfy the plan

**Location.**
- **E1:** `src/upms/index.py`, `Snapshot._present_sources` (called from `Snapshot.evaluate`). When the rendering is satisfied but unmatched and the source is not already matched, it writes `out.matches[source.ref] = ((start, end),)` and `original_fact(..., rendering_revision=...)`, with `via: original` and `representation: original`.
- **E2:** `src/upms/e2.py`, the fallback loop at the end of `evaluate` (`if yes and ref not in matches and span.citation not in matches: ... matches[span.citation] = [index.original_fact(...)]`).
- **Oracle:** `src/upms/index_reference.py`, `copies` in `match` and `exact`.
- **Test enshrining it:** the `(Not(Term("fixed")), spans[0].ref)` case and its `rendering_revision` assertion in `tests/test_index_e2.py::Offline::test_T142_offline_segment_and_reference_agree`.
- **Mutants protecting it:** `c10a_e1_copied_satisfaction_dropped` and `c10a_mixed_copied_satisfaction_dropped`.

**Why the rule is unsound.** An original span the evaluator has evaluated and found satisfying is always in `matches`. E1 evaluates original spans first, and `hit is not None` puts them in matches. E2's final filter keeps every satisfied original. So the fallback fires only when the original span did **not** satisfy the plan, or was not evaluated: unknown, or outside the snapshot, in which case `render_input` supplies it.

The brief's premise ("no reportable fact only because its witness lies in copied text") cannot hold when the original satisfies, because then the fallback is skipped. In every case where it does fire, it asserts an original-text match that is false or unestablished. That breaks D4 §9.4 ("never appears as an original-text match") and RT13 ("A lexical match names the representation it matched in"). It also misstates an exact fact under Definition 16.2.

**Counterexample: E1, exactly the committed fixture.**
1. The original is `"He did not merge PR #123. fixed PR#456."`. Among other edits, the rendering inserts `" "` inside "fixed", giving "fi xed".
2. The plan is `Not(Term("fixed"))`.
3. The original contains "fixed", so it is false. The rendering lacks "fixed", so it is true, with answer `()` and no reportable range.
4. The fallback adds `matches[(original, 0)] = ((0, len),)` with the fact `{"via": "original", "representation": "original", "span": (original, 0), "rendering_revision": "rendered"}`.
5. The test asserts exactly this. The result thus reports, in the exact group, the original span that contains "fixed" as satisfying `NOT fixed` through its original text.

**Counterexample: mixed E2 plan.**
1. The original is "He fixed it in #123.". The rendering inserts " [the bug]" after "fixed", giving "He fixed [the bug] it in #123.".
2. The plan is `And(Structural("issue", "#123"), Not(Phrase("fixed it")))`.
3. For the rendering, `issue:#123` is true. It is copied, so the fact is suppressed at atom level (`_canonical_match` returns `(True, None)`). `NOT "fixed it"` is true because the insertion breaks the phrase. The rendering is therefore true with no facts.
4. For the original, `NOT "fixed it"` is false.
5. The fallback reports `(original, 0)` via `original`, a span that visibly contains "fixed it".

**Bounded repair.**
1. When a satisfied rendering has no reportable fact, report the **rendering** item, keyed by the rendering ref, with a rendering fact: `via: rendering_insertion`, `representation: rendering`, `revision` the rendering, `span` the citation, `match_ranges: ()` (or the suppressed copied witnesses), and interpretation/unconfirmed. Never report it as an original fact.
2. This stays inside the accepted enumeration. If the original does not satisfy and the rendering does, only the insertions can explain the difference, so `rendering_insertion` is accurate.
3. It keeps the brief's goal that no satisfied rendering becomes absence.
4. Optionally, make the E2 copied-fact suppression plan-level, as E1's already is: suppress only when the original span itself satisfies the plan. Then the suppressed witnesses can be reported.
5. Mirror the change in the oracle's `copies`, change the two fixture expectations, and re-aim the two fallback mutants at the new rule.

**Why this blocks and is not a limit.** It is narrow: it needs a rendering that satisfies a plan only through something its insertions broke, under negation. But it is a false exact original-text attribution codified in tests and protected by mutants. A limit statement cannot make an RT13 violation acceptable, and the repair is local.

### F-I10AC2-02: Minor. Migration 10 rewrites the `source_classes` of committed revisions in place

**Location.** `src/upms/db/migrations/0010_rendering_extent.sql:8-18`.

**Authority.** Core 6.29 §5 (line 262) makes revisions immutable, with source classes as a common field. Events are "immutable observations" (line 94). Changes to a record go through new revisions or controls, and D4 §5.4's MIGRATE concerns schema compatibility, not relabeling provenance.

**The in-place UPDATE also leaves dependent state inconsistent:**
- Notes and processing records already written from releases of the rendering keep the old union, because `released_classes` read it at write time.
- E1 segment processing records and manifests keep the old input classes. Only E2 readiness is cleared.

**Harm is bounded.** No database at migration 9 exists outside tests, migration 9 was never accepted, and the update only adds classes, which is conservative.

**Repair.** Replace the UPDATE with a fail-closed guard: refuse the migration while `canonical.rendering` is non-empty, naming the rebuild-and-re-render path. Alternatively, since migration 9 is undeployed, state in I-104 that migration 10's data step exists only for test databases and is not a precedent. The `DELETE FROM serving.e2_ready` step is sound and should stay.

### Observations

- **O2-1 (oracle independence):** Boolean evaluation is now independently implemented. The citation fallback is shared by design, so agreement does not validate it. That is how F-I10AC2-01 passed.
- **O2-2 (the interim `via` mapping):**
  - The mapping is within D4 §10.5 and annex R4/R7.3's enumeration. `rendering_insertion` for E2 facts through inserted text matches R7.3.
  - `original` for declared terms, referents and tags stretches R4's meaning ("reached through the original text"). The fact's `kind` disambiguates.
  - For a **rendering's own** declarations, the fact has `via: original` with `representation: rendering`, the rendering as `revision`, and the source span as `span`. A consumer could misread this as a declaration of the original record.
  - This is acceptable as an interim value pending SC-I10AC-01. Increment 11's text rendering should state the declarer.
- **O2-3:** `canonical.span.source_class` for a rendering stays `M`, with the record union applied only in `lexical.spans` when `confidence=True`. Any future consumer of the stored column must apply the same override. I-99 records this.
- **O2-4:** the `_PATH` lookbehind change alters version-1 recognition on inputs like `"a.C:\x"`. Add it to I-101's fixture list, or accept it as defined behaviour.
- **O2-5 (mutant rebindings):** the five rebindings preserve their claims.
  - `i3_07` is rebound to the current referent check.
  - `i4_05` changed only a trailing comma.
  - `i8_02` still deletes the `require_local` line.
  - `c8a_token_age_unchecked` now removes the default 24 h bound while keeping the 1 h `continuation` lifetime. That is faithful to its "I-69 24 h" label.
  - `c8a_token_kind_unbound` binds the new `_aad(..., bind)` signature.
  - `check_anchors` runs before the control. `main` now raises rather than recording an invalid row if an anchor changes after the preflight, which is acceptable.
  - The 16 new `c10a_` mutants each target their repaired claim. Two of them protect the rule F-I10AC2-01 rejects.

## 6. Disposition of the revised readings I-99 to I-104

- **I-99:** accepted. The stored `M` marker and the read-time union are recorded (O2-3).
- **I-100:** accepted. The projection rule, split-word hits and coordinate systems are clear.
- **I-101:** accepted, with the cap, linearity and pinned spellings; add O2-4.
- **I-102:** accepted as the interim mapping, pending SC-I10AC-01 (O2-2). Its suppression rule for rendered extractions is correct for truth and for deduplication.
- **I-103:** accepted for negation normal form, three-valued truth, whole-representation truth and unprocessed-span unknowns. **Not accepted** in its sentence "If a rendering satisfies the formula and produces no reportable fact, the result cites the original span under `via: original`" (F-I10AC2-01).
- **I-104:** accepted, including the per-segment tag limit and the status readiness. Its migration 10 sentence needs F-I10AC2-02's repair or a scoping statement.

## Decision: NO-PASS for increment 10a within its stated scope

The decision rests on F-I10AC2-01's concrete counterexample. It is the committed fixture `Not(Term("fixed"))`: the original span, which contains "fixed", is returned as an exact original-text match for `NOT fixed`. The mixed E2 case `And(issue:#123, Not("fixed it"))` behaves the same way.

**What I checked and found sound:**
- every first-round repair (F-I10AC-01 to F-I10AC-05 and the observations), as listed in §4;
- the double-negation and De Morgan cases;
- the E2 whole-extent truth;
- the copied-fact suppression in E1 and E2, which prevents double reporting;
- the worker's reduced inputs;
- extractor linearity, which I measured;
- status readiness;
- the mutant preflight and the rebindings;
- regressions in `index_jobs` (prune conflicts now keyed on `satisfied`), `lexical.spans`, `daemon.op_status` and `restore.status`.

The repair for F-I10AC2-01 is local. Any later PASS remains conditional on every mutant in `tests/review_mutants_result_increment_10a_repair1.md` being killed by its intended test, with the two fallback mutants re-aimed. I have not seen that file.

## Closing answers

- **Material findings:**
  - one blocking finding, F-I10AC2-01;
  - one minor finding, F-I10AC2-02;
  - observations O2-1 to O2-5;
  - no new SERIOUS CHALLENGE.
- **Realized results and null envelope:**
  - I reviewed the reported suite, Unix-run and mutant claims as documentary only, and ran none of them. The mutant result file was absent.
  - I produced one realized result: a timing and behaviour probe of a scratch copy of the repaired `eq.extract` on 14 synthetic adversarial inputs and 6 spelling checks.
  - **Not examined:** live PostgreSQL behaviour, migration 10's execution, the socket transport, release races, purge, and every increment-10b surface.
- **Variants evaluated:** one probe script, run once over the repaired extractor. Its only comparison was with my first-round probe of the old extractor. I compared no implementation variants and selected nothing on results.
- **Recorded tensions against the relied-on D1 and D2 authority:**
  - **Searched:** D1 1.22 for F-43, Definitions 16.2 and 16.10 and the discovery-route definition; D2 1.11 §3.1 (negation normal form) and §§3.3–4; core 6.29 for revision and event immutability (lines 94, 118, 262, 370); D4 0.51 for append-only and immutability statements and §5.4; the first-round Claude and Astra records; Sol's round-one report.
  - **Found:** no recorded D1/D2 tension. F-I10AC2-01 is an implementation rule (from the repair brief) that contradicts D4 §9.4 and annex RT13. It does not reveal a defect in D1 or D2. F-I10AC2-02 bears on core §5's immutable revisions.
  - **Could not reach:** remote issue trackers, private review channels, and anything outside the repository.
