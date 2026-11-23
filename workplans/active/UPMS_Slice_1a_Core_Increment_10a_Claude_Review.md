# UPMS Slice 1a-core Increment 10a Review (Claude)

## 1. Reviewer, harness and date

- **Reviewer:** Claude, Anthropic family. Model Opus 5.5 (`claude-opus-5-5`). This is the independent review from outside Sol's family that the request's §2 and §6 name.
- **Harness:** Claude Code (Agent SDK subagent).
- **Date:** 23 November 2026.
- **Mode:** read-only.
  - I wrote, created, renamed and deleted no file in the repository.
  - I ran no tests and no git command that changes state.
  - I left `src/` and `tests/` untouched.
  - The only programs I ran were `sha256sum`, `grep`, `sed` and `git show`/`git diff` (read-only), plus one timing probe: a copy of `src/upms/eq.py`, made in my scratchpad outside the repository and run with `python -B -I`.
- **Subject:** commit `623fa9e` ("Build increment 10a"), with request commit `a8c87ff` on branch `upms-candidate-6-d1-formulation`.

## 2. Files and hashes checked

Every hash below was computed with `sha256sum` and matches the request's §3 table. The request file itself is `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10a.md`: `fdb9c73130bf6630b7b940bed2154c7f51415ec7562a9e959155cf00a5c114d5`.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `workplans/active/UPMS_Owner_Questions_10_2026-11-23.md` | `6a8902de734e4a43436caa7009538ba6ce83b8bf14f36e4fa85951df2bcf1a4d` |
| `.dev/runs/s10a/brief.md` | `209de512d760ca594e503a15862afe74560b5ac6b854acd92f416edba92ea274` |
| `.dev/runs/s10a/report.md` | `c16df0733fe1a970fa5b5988cb9c15b0df559ced77112e8035cc02c7a8dc4683` |
| `src/upms/README.md` | `c634695e6b903425634b50e37531fcb4403a2d67300574bb25e4316fdfa763f5` |
| `src/upms/rendering.py` | `40bea02e405dac36736372d78e8a0da3b6eba1edd44c4bc486068e477575ff40` |
| `src/upms/eq.py` | `b209c43ee5f9b855c89812e72429a88ce26a9a13dd1b8f928e4653eb9cc5666f` |
| `src/upms/e2.py` | `105491175031082bbb89ecd87726dee1723364646fc413d28163662b3ca261f6` |
| `src/upms/db/migrations/0009_rendering_e2.sql` | `821453374c666b8af2d44e26386e4600ee318b9a39cd59558cd1ef9773a04d82` |
| `src/upms/capture.py` | `d310c60dd95ef4b2b2ff49c907fa3d7016f01aad02261b8ef11201d59a522e1d` |
| `src/upms/daemon.py` | `616aabc458d5237f10e016458ca1bc4290eaa3d91a80b58e52cbf7dab5667345` |
| `src/upms/mcp.py` | `cdc0596d3793e78518a026e1e5ba2348d6cdcc6336c5b55c32a8705c2d4d6599` |
| `src/upms/authz.py` | `cf33fbccb7c2e44a2dd822219aaeda19c0695377fbe1ef8276cabebeae8c814c` |
| `src/upms/reads.py` | `338efa7a84cd1123402b9efe7b802c3bddf57fe8387b66e4ccea4596cbbc5a65` |
| `src/upms/analyzer.py` | `4e7b5d06ab201327bd4a953c089e7c6271af5cd71e60351c1db0cf187c462192` |
| `src/upms/lexical.py` | `e81467c6ce17be8dbf6b5e73381aef9960cb49f0b257aec3210fe570ee0dbbcf` |
| `src/upms/index.py` | `8590c4ad7cf7fdad5f0c512d9d88c04a64721715ac5adc91267b05e1a42fe6e3` |
| `src/upms/index_jobs.py` | `527ad3ebc379eb734cffdf49da0215397425808092ce767443bc3ce8d860f5a7` |
| `src/upms/index_reference.py` | `6b56bd6e8d1b4fcd65d106beeae0005c81a2cf4e5e1bccddd866a4de7225a8e5` |
| `src/upms/worker.py` | `097d4ddf8e7861730c475a6ed0c3fe061f5ac1e5bc14bcc274431a0a23cca8dc` |
| `src/upms/cli.py` | `ed51c49486b1eab7ec2c4cb973ea7a824bc6cf8374c4eee387bf09e5e63c53de` |
| `src/upms/db/migrate.py` | `d01835ee708b3e505976c160ea8d15388f9c711dd63bdb2e9303952d5ac78e1c` |
| `src/upms/db/migrations/0008_lexical.sql` | `9dc3b5a908490d36898eb2ed04db990493a1e56b72b3ce0c0a70947e471cb399` |
| `src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` |
| `src/upms/crypto.py` | `8dd16e6d27a3833bfd720df4445cf39f4e3e06248a382004bcb9ae9a6ca04eee` |
| `src/upms/keys.py` | `c16cb4f7ab6d66bb42185d1b8ca0e9c75ca53c0347f5bdc31010f8dd1798369a` |
| `src/upms/release.py` | `316a7578a2b555ce461a2602c7786c2ab9c76f39e148c52e51a6608e864c2dd0` |
| `src/upms/delivery.py` | `8b10eff738453eaaf8cd8ed53fcf4a4d1410ff5c1878028fe0e608015b83c026` |
| `tests/test_index_e2.py` | `b5b7cce0bbbf5a0144266a0361852b18a5cf1326c3488cf698bfe3f02fd6e217` |
| `tests/test_index.py` | `423c1ee23e748b76902b31f066900a37ab557673bdd0ba5e02f427b5f4abd166` |
| `tests/test_skeleton.py` | `4287403edf73b997f17acb08938ba93bacd678fb00eb34530c2a76580e66b776` |
| `tests/review_mutants.py` | `5d23be5d010042914ab66b681e7a8a94c6ca937bb6607c90d087087ef791bb42` |
| `tests/README.md` | `6a434ccebe99f3e092272ec27ac98389dc83067885375cb291b3552e016234a0` |
| `tests/base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` |

`tests/review_mutants_result_increment_10a.md` did not exist yet when I checked, so the mutant outcomes were not available to me.

## 3. SERIOUS CHALLENGE, and disposition of Sol's two

### SC-I10AC-01: the `via` enumeration has no value for declaration and tag matches in E2

- **Routed to:** D3 annex 6.28 R4, the earliest owner, with D4 §10.5 following it.
- **Blocks 10a?** No.

**The contradiction.**
- Annex R4 fixes `via: original | extraction | rendering_insertion`, and D4 §10.5 repeats it. §10.5 defines `extraction` as "an E2 rule match".
- But D4 §8.4 ("Declarations ... indexed into E2"), D4 §9.2 and annex R2 put declared index terms, referents and restriction tags in E2.
- A structural match through any of them is not a rule match, so the accepted enumeration has no truthful value for it. Labeling it `extraction` would misstate its provenance.

**What the implementation does.** It patches around the gap: `src/upms/e2.py:126` emits `via: "declaration"`, a value outside the closed enumeration, and uses it for **restriction tags** too. Tags are not declarations (O-6).

**Why this does not block 10a.** No `MemoryResult` is serialized in 10a. Increment 11 will need an accepted value, for example a `declaration` value for declarations and a separate one for tags.

**Recommended answer:** add the value or values in R4 and in D4 §10.5.

### Sol's challenge 1 (R-24 against §9.2): not sustained, editorial only

- **What R-24 means.** "Invoke no processor" means no processor that needs an eligibility binding (`scope_config.eligible_processors`) and restore review. Compare D4 §8.3, where language identification is "a processor" that does not run under containment.
- **What §9.2 requires.** It makes rule extraction UPMS processing, which needs a processing record and a manifest.
- **They are compatible, and the implementation meets both.** It records each E2 job as processing (`index_jobs.py` `begin` and `_record`) and checks no processor eligibility for E2.
- **The tension is one of wording:** §9.2 says "before the processor receives input" about rule extraction. I recommend a D4 editorial clarification at the next revision.

### Sol's challenge 2: split

- **D4 §5.2 `segment.tier` (`E1`, `A`) omits `E2`.** §9.3 and §9.5 (`upms rebuild --tier E2`, "the old segments serve until the new set covers the population") require E2 published sets. Migration 0009 extends the enumeration, which is the plain reading. This is a D4 editorial gap; it is not sustained as serious.
- **`via` for declaration hits:** sustained as SC-I10AC-01 above.

The SC-I9-01 and SC-I9-02 challenges remain with the owner, unchanged by 10a.

## 4. Findings

### F-I10AC-01: Major, blocking. E2 records a rendering's copied identifiers nowhere, so mixed plans over renderings state false absence and false exact matches

**Location.**
- `src/upms/e2.py:50-52`: `sources` yields a rendering's extractions only if `rendering.intersects(hit.byte_range, inserted)`.
- These facts are combined in `src/upms/e2.py:291-325`, where a structural leaf is `False` on every evaluated span with no posting.
- The oracle shares the rule at `src/upms/index_reference.py:299` (`mask is None or any(mask[a:b])`), so `verify_against_reference` cannot catch it.

**What the authority requires.** Annex R7.3: "Both versions are indexed in E1 and E2". E1 indexes and evaluates the whole rendered text, then reports only insertion-touching hits (`index.py:388-399`, `satisfied` at :406). E2 instead records, for the rendering representation, only identifiers that touch insertions. The same rendering span therefore has two different textual extents inside one plan.

**Counterexample.** Both E1 and E2 are built and published, covering every span.
- Event E has span 0, "He fixed PR #123."
- Rendering R over (E, 0) has one insertion, " [Bob]", at offset 2, giving the rendered text "He [Bob] fixed PR #123."

Case 1: `And(Term("Bob"), Structural("issue", "#123"))`, through `IndexJobs.evaluate`.
1. For E: Bob is false and issue is true, so E is false.
2. For R: Bob is true, with a `rendering_insertion` fact. `issue:#123` is evaluated with no posting, so it is false, and R is false.
3. `matches == {}`, no span is unevaluated, and every part is `evaluated`. So `ExactExecution.absence` is `True`.
4. The answer would state "No item of the population satisfies the plan at these versions." Yet R's rendered text contains both "Bob" and "#123", the very join a rendering exists to enable ("who fixed #123?").

Case 2: `And(Term("Bob"), Not(Structural("issue", "#123")))`.
1. For R: Bob is true, and NOT(false) is true. R is reported in `exact` with a `rendering_insertion` fact citing (E, 0).
2. But (E, 0) is the original span whose E2 record holds `issue:#123` at the same extractor version. The answer cites as satisfying "NOT issue:#123" a span that visibly contains, and has recorded, #123.

Both cases break F-45 and RT4 (absence only when no item satisfies the plan). Case 2 is a confident exact falsehood. The "recorded extent" reading in D2 §4 item 4 does not cover it: the extractor did not miss #123. The implementation chose not to record it for the rendering representation.

**Bounded repair.**
1. In `e2.sources`, record every extraction over a rendering's rendered text, keeping its rendered byte range.
2. In `lookup` and `_canonical_match`, set the structural leaf's truth from any recorded posting.
3. Emit a reported fact only for postings that touch an insertion, or whose projection is not an original extraction. Renderings already need a fact to be reported (`e2.py:323-324`), so `issue:#123` alone still produces no double report.
4. Mirror this in `index_reference.exact`, applying the mask to facts only, not to truth.
5. Add the two cases above to `tests/test_index_e2.py`, with a `c10a_` mutant that restores insertion-only truth.

**Alternative.** The owner could instead scope this as a limit ("structural atoms over renderings see inserted identifiers only; mixed plans over renderings are not exact"). I do not recommend it: the scoped statement would contradict annex R7.3 and allow false absence statements.

### F-I10AC-02: Minor. A rendering's classes can omit the class of the original bytes it copies, and its span class is fixed to M

**Location.**
- `src/upms/capture.py:458-461`: `record_classes` is the run classes, plus M, plus the released union.
- `src/upms/capture.py:443`: the single rendering span is inserted with `source_class` `"M"` regardless of marks or the source.

**What the authority requires.**
- D4 §8.1's literal rule is M plus the released union plus marks, and the code meets it.
- But core §7.1 ("Model-derived objects carry M plus the union of input classes") and D4 §8.1 ("a span captured as R stays R") make the copied original an input whose class UPMS knows exactly. The rendered payload (`rendering.apply` over `original[a:b]`) contains those bytes verbatim.

**Counterexample.**
1. The owner runs `upms add --file`, so the span's class is R.
2. A fresh agent session, whose group has had nothing released, receives that revision ID in chat and calls `upms_add_rendering` over it with no marks.
3. The rendering's `source_classes` is `["M"]`, and its span's class is M. The R text it contains has lost R.
4. When the rendering is later released, the next session's notes inherit only M.

The test `test_T163_MCP_accounted_capture_classes_lineage_and_encryption` hides this by calling `expand` on the source first.

**Repair.** Add the `of_revision` record's `source_classes` (and those of the links, if wanted) to `record_classes` in `apply`. Record a reading for the single span's class, or set it to the record union.

### F-I10AC-03: Minor, best stated as a limit. An insertion that splits a word creates rendering-only tokens that are dropped, giving E1 false absence

**Location.**
- `src/upms/index.py:390`: `touched` needs a hit to overlap an insertion strictly.
- `src/upms/rendering.py:102-104` defines `intersects`.
- The oracle `_added_hits` (`index_reference.py:211-218`) requires `any(mask[a:b])`.

**Counterexample.**
1. The original is "fixed". The rendering inserts " " at offset 2, giving "fi xed".
2. The query is `Term("fi")`. The rendered hit is (0, 2), and the insertion is (2, 3).
3. The hit does not overlap the insertion, so `answer` becomes `None`. The original has no "fi".
4. `Execution.absence` becomes true, although the rendering representation contains the word.

**Repair.** Drop the overlap precondition and keep only "projection not among the copied matches". Mirror this in the oracle.

### F-I10AC-04: Minor. The rule extractor is quadratic on punctuated runs, so one note can stop E2 publication for its scope

**Location.** `src/upms/eq.py:13` (`_URL`: `\b[a-z][a-z0-9+.-]*://`) and `src/upms/eq.py:14-16` (`_PATH`: `{_COMPONENT}[\\/]` at every start that follows non-word punctuation).

**Measurement.** I ran a scratch copy of `eq.extract` on `"a." * n`:

| Input | Time |
| --- | --- |
| 8 KB | 0.33 s |
| 16 KB | 1.35 s |
| 32 KB | 5.3 s, of which `_URL` took 2.4 s and `_PATH` 3.0 s on 32 KB alone |

A "-"-separated run behaves the same way.

**Effect.** Extrapolated, a 1 MiB span (the inline limit, §8.2) takes over an hour. Each E2 job holds 60 s unit and index leases (`worker._extract`), so the job fails every time. E2 then never publishes for that scope, and every structural route there reports unevaluated forever. The text can come from an X-marked note or a pasted document.

No false answer results; this is availability and the R15 cadence.

**Repair.** Make the scheme and component runs possessive or atomic (`regex` with `*+` and `++`), or prefilter the starts. Cap the candidate token length, and add a timing fixture.

### F-I10AC-05: Minor. The E2 worker receives protected fields it does not need

**Location.** `src/upms/index_jobs.py:362-380`. `input_fields` returns the whole sealed rendering blob, which holds the edit texts, every `basis`, `context_drawn_on` and the marks, and the declaration bodies, which hold `mention`s.

**Why it matters.** Extraction needs only the insertion offsets and lengths, the `index_term` terms and the referent IDs. The worker decrypts them all under its leased unit key. This sits against S-1's need-to-know intent ("only the canonical columns indexing needs").

**Repair.** Have upmsd return only the insertion ranges and the index-term values, still bound to the manifest.

### Observations: limits, non-blocking

- **O-1 (I-104): E2 checks tags per segment.** `e2.py:165` refuses a whole segment when the caller cannot satisfy the union of its inputs' tags. `TAG_SEMANTICS` is empty (`authz.py:44`), so one tagged record makes E2 unavailable to every caller in that scope. E1 makes no such check. It is conservative and leaks nothing, but it is inconsistent across tiers and should be stated as a limit.
- **O-2: the oracle's recognizers are not independent.** The reference matcher's E2 recognizers (`index_reference.py` `_identifiers`) nearly transcribe `eq.py`'s patterns. Agreement checks E2 storage, publication, locators and combination, not recognition. It also shares the semantics of F-I10AC-01 and F-I10AC-03, so it could not catch them. The rendering-insertion projection is genuinely re-implemented, with a byte mask.
- **O-3: what extractor version 1 recognizes**, under the F-43 limit:
  - not recognized: "PR#123" (lookbehind), the ISO 8601 reduced-precision "2026-11", and "100 km/h" as a quantity;
  - recognized wrongly: "5551234" as an ordinal date, "km/h", "and/or", "TCP/IP" and "1/2" as paths, and "2026-1123" (mixed formats) as a date.
  - Recommendation: list these in I-101's fixtures so that ε_x (D2 §9.2) has a baseline.
- **O-4: E2 keyed hashes are the full 256-bit HMAC** (`e2.py:17`), where the D4 §22 initial default says truncation to 128 bits "for index terms and identifiers". I-102 records this. It is harmless and within §9.6.
- **O-5: `upms status` reports E1 readiness only** (`restore.py:979-983`). E2 readiness is not shown.
- **O-6: tags are labeled `via: "declaration"`** (`e2.py:126`). Fold this into the answer to SC-I10AC-01.
- **O-7: route facts mix coordinate systems.** `match_range` and `match_ranges` are rendered-text offsets, while `byte_range` and `span` are the original's. They are documented only by the presence of `rendered_text`. State this in increment 11's response contract.
- **O-8: test fixture coverage.**
  - Every integration fixture uses `of_span: 0`.
  - T163's second insertion, "[4 November]", is exercised only offline.
  - CH-3 redaction is simulated with a `redaction` control, not the `redaction_of` edge path. The view and `rendering.inactive` cover both, by inspection.

### Checked and found sound

These checks are by reading only; I ran no database tests.

- **Insertion-only edits.** `parse` requires exactly the four keys, so there is no delete or replace field. `apply` refuses offsets past the end and on UTF-8 continuation bytes, and keeps equal offsets in submitted order.
- **Writing over unreadable or retired text.** Readability is checked for the source, each link and each context. `inactive` covers corrections, redactions, supersession and `redaction_of`, and tombstones come through `readable`. These checks run in the snapshot and again under the fence (`capture.py:401-405`, `:455-456`). Renderings of renderings are refused (`kind = 'event'`).
- **Declarations, encryption and acknowledgement.**
  - Declarations are required, `none` alone is accepted, and unreadable referents are refused.
  - The rendered payload, the edits (in `canonical.rendering.sealed`), the declarations and the frame are all sealed.
  - The acknowledgement is a size-only envelope with no submitted text, and it adds the `renders` and exposure edges.
- **E1's rendering keyed domain.** E1 keys rendering terms in their own domain (`analyzer.keyed_term(..., representation)`), cites the original span, and labels matches interpretation/unconfirmed.
- **Retired renderings.** They are excluded at a new snapshot (`serving.rendering_retired` plus `inactive`) and from rebuilt bodies.
- **E2 storage and keys.** Bodies are AES-GCM sealed postings under the scope key, with no plaintext. A wrong or missing key returns `index_key`, not "no match". Pending spans are unknown, including under NOT.
- **Publication.** It is atomic in one fenced transaction, and pinned snapshots keep the old set.
- **Processing (F1-man).** The manifest and the `uncertain` attempt commit in `begin` before any key or field reaches the worker. Records carry M plus the input classes and the union of the input tags.
- **Worker grants (S-1).**
  - Its new column grant is only `(tenant_id, revision_id, of_revision, of_span)`.
  - DML on the auto-updatable view `serving.rendering_retired` is revoked.
  - `index_fields` is bound to the job's units.
- **Regression.** The E1-only paths are unchanged when no renderings exist (`Snapshot.evaluate` splits by representation), and `reads.target` now refuses non-event kinds.
- **Mutants.** The `c10a_` mutants are well aimed; each one I traced would be killed by its named test if run. None covers F-I10AC-01, F-I10AC-02 or F-I10AC-03.

## 5. Dispositions of readings I-99 to I-104 and of the split

- **I-99:** accepted, except its classes: F-I10AC-02.
- **I-100:** accepted for E1, with F-I10AC-03 as a stated limit. The `und` fallback for multi-script renderings is a stated degradation.
- **I-101:** accepted as version 1's definition, with the O-3 limits and the F-I10AC-04 repair. "A rendered extraction touches added bytes" is **not accepted** as the rendering's recorded extent (F-I10AC-01). It may remain the rule for which *facts are reported*.
- **I-102:** accepted, subject to SC-I10AC-01, O-4 and O-6. The absence reading ("E2 covers only values recorded by the named version") is consistent with D2 §4 item 4 and D1 F-43.
- **I-103:** accepted for three-valued combination, unprocessed spans and the key check before lookup. It is not accepted while F-I10AC-01 stands.
- **I-104:** accepted, with O-1 as a stated limit and F-I10AC-05.
- **The split (§1):** accepted.
  - 10a needs no model, builds no stand-in embedder, and takes only CH-3's rendering-only branches.
  - CH-1, CH-2, X27's A branches, Q2-2 and the CH-3 similarity branch stay with 10b.
  - No case closes here, consistent with workplan §4.1.

## Decision: NO-PASS for increment 10a within its stated scope

The decision rests on F-I10AC-01's concrete counterexample: a false absence statement, and a false exact match through a negated structural atom, for mixed lexical and structural plans over a rendering. The repair is small (about 4 changes plus tests). F-I10AC-02 to F-I10AC-05 are non-blocking and can be repaired or scoped in the same round.

A later PASS also remains conditional, as the request states, on every mutant in `tests/review_mutants_result_increment_10a.md` being killed by its intended test. I have not seen that file.

## Closing answers

- **Material findings:**
  - one serious challenge (SC-I10AC-01);
  - one blocking finding (F-I10AC-01);
  - four minor findings (F-I10AC-02 to F-I10AC-05);
  - eight observations (O-1 to O-8).
- **Realized results and null envelope:**
  - I reviewed the reported suite, Unix-run and mutant claims as documentary only. I ran none of them, and the mutant results file was absent.
  - I produced one realized result of my own: a timing probe of a scratch copy of `eq.extract` on synthetic adversarial strings, plus extractor outputs on 14 hand-written strings.
  - **Not examined:** live PostgreSQL behavior, the socket transport, release races, physical purge, and any increment-10b surface.
- **Variants evaluated:** one probe script with two runs over the same code. The first timed the whole extractor at 4 sizes, plus 3 hyphen sizes and 14 strings; the second timed each of the 6 patterns at one size. I compared no implementation variants and selected nothing on results.
- **Recorded tensions against the relied-on D1 and D2 authority:**
  - **Searched:** D1 1.22 for F-43, Definition 16.2, Definition 16.10 and the discovery-route definition (line 673); D2 1.11 §§3, 4 and 9.2 to 9.4; `history/SEMANTIC_EVOLUTION.md` for renderings, E2 and structural atoms; the increment-9 Claude and Astra review records for D1/D2 challenges; owner questions 10.
  - **Found:** no recorded tension with D1 or D2 bearing on 10a. F-I10AC-01 is an implementation inconsistency with annex R7.3 and F-45, not a tension with D2 §4 item 4. SC-I10AC-01 is a D3/D4 enumeration gap. The earlier F-I9C-02 challenge (zh segmentation) does not bear on 10a.
  - **Could not reach:** remote issue trackers, private review channels, and authority texts outside the repository.
