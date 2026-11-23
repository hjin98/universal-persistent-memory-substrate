# UPMS Review Request: Slice 1a-core Increment 10a, Second Repairs (Delta Review)

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for the third round of increment 10a's two reviews, read-only

**Please review the second repairs of increment 10a against your second review, and decide as stated in §4.** This is a delta review. The rest of the increment stands as your second review found it. The second-round request is `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10a_Repairs.md`.

## 1. What happened

**Both second reviews were NO-PASS on the same defect.** The citation fallback reported a rendering-only satisfaction as an original-text match of a span that does not satisfy the plan:
- F-I10AC2-01 in Claude's review, `workplans/active/UPMS_Slice_1a_Core_Increment_10a_Repairs_Claude_Review.md`;
- F-I10AR-01 in Astra's review, `workplans/active/UPMS_Slice_1a_Core_Increment_10a_Repairs_Astra_Review.md`.

The rule came from Claude's first repair brief, not from Sol's reading of it.

**Both reviewers also found** that migration 10 rewrote committed records' `source_classes` in place (F-I10AC2-02, F-I10AR-02). **Astra found** that `expand` reported a rendering span's stored class, not the record union (F-I10AR-03).

**The repairs.** Sol made them in its resumed session, from Claude's brief `.dev/runs/s10ar2/brief.md`; Claude decided them under D-147:
1. **The fallback, in E1, E2 and the oracle, each independently:**
   - if the original span itself satisfies the plan, it alone is reported;
   - otherwise the satisfied rendering is reported under its own revision with `via: rendering_insertion`, `representation: rendering`, empty match ranges, interpretation/unconfirmed, and the original span cited.

   No original fact is produced for a span that does not satisfy the plan.
   - **Tests:** the reviewers' three counterexamples, an original-only case and an original outside the evaluated population.
   - **Mutants:** the two fallback mutants are re-aimed; a new one asserts the false original attribution.
2. **Migration 10:**
   - **removed:** its `UPDATE`;
   - **added:** a fail-closed guard, which raises if any rendering record lacks a class of its source and names the path of rebuilding the database and re-adding the renderings;
   - **kept:** the E2 readiness invalidation.
   - **New mutant:** one that bypasses the guard.
3. **`expand` and span classes.** Targeted `expand` now serves a readable **rendering** revision, through the existing authorization and release path. Before this round it refused every non-event revision. It reports the effective span-class union and labels the item as an interpretation with `via: rendering_insertion`. **This widens `expand`**; please judge it against D4 §10 and §12 (§3, item 3).
4. **O2-4 and O2-2:** the `"a.C:\x"` fixture is pinned, and I-102 records that increment 11 must say who declared a term.

Sol's report is `.dev/runs/s10ar2/report.md`. Claude changed nothing in this round.

## 2. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message.

**Reported results:**
- **The suite:** 468 tests, OK, 7 skipped (Unix-domain socket tests and the `o200k_base` test), with PostgreSQL over TCP in Claude's sandbox; source `tree_digest` `80a38ba57c8ca63acacf41dbe4788d0e86b4a66736df291ebb003070b4d97a0d`.
- **The owner's-terminal run, with Unix-domain sockets:** `tests/test_daemon.py`, `tests/test_skeleton.py`, `tests/test_index.py` and `tests/test_index_e2.py` gave 132 tests, OK, 1 skipped (the `o200k_base` test).
- **The hand mutants:**
  - **What runs:** 176 mutants (62 `c10a_`, 114 earlier), on this exact tree while you review. That is all `c10a_` mutants and every earlier mutant on a file changed since increment 9's PASS. They run against the same eleven modules as in round two.
  - **Where results go:** `tests/review_mutants_result_increment_10a_repair2.md`, filed with your reviews.
  - **Conditions:** a PASS is **conditional on every mutant being killed by its intended test**.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Accepted D2 1.11 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | Accepted retrieval annex 6.28 |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10a_Repairs.md` | `024873261b435d08f780d28d8b4d4828943262689b1a879fc64ca2f64e938153` | The second-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10a_Repairs_Claude_Review.md` | `8ccc68fa2434379483637f8005bfc50c28ae3f34b885696d2f5412c3e0d71d41` | Claude's second review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10a_Repairs_Astra_Review.md` | `22fec2123030841d569141dd4fc32dc82d385c3a21e31679ba09c63c66efda08` | Astra's second review |
| `.dev/runs/s10ar2/brief.md` | `71f6e67a2f48509d850cb228d460f9d4c00d643e1d5ff4c640122370fd5d28e7` | Claude's brief to Sol (untracked) |
| `.dev/runs/s10ar2/report.md` | `678a97939e733408fa08723eeaa9938cefacd6deaf25f7c44582590ec90c2fca` | Sol's report (untracked) |
| `src/upms/README.md` | `a83227a3c7f21866a22770461d6aa3a63453df424ab2c4f7c687511876c99e06` | Subject (changed in the second repairs): I-99 to I-104 |
| `src/upms/index.py` | `5b44571a12c1e3bcfeef83e3c596a87eb540bf9281aabf58952254c958fa0804` | Subject (changed in the second repairs) |
| `src/upms/e2.py` | `f1530ea70d53563da2b2762c26d0e70b02e4979fb4e2870755edc4fa7a04f465` | Subject (changed in the second repairs) |
| `src/upms/index_reference.py` | `ca9d249e1a0fb808257680cda7f4f411d4a1162987ba7dc95e55c18cbe6ddfd7` | Subject (changed in the second repairs) |
| `src/upms/reads.py` | `22acb3a2406b4cf59b8b486cb350f6aa8b089d3d0c6ac7d8ade77275ea48abd0` | Subject (changed in the second repairs) |
| `src/upms/db/migrations/0010_rendering_extent.sql` | `51cb0a53663ac5f21ac74d91ffd9b8c01fa3f3c75d5d7cf3b0438cffda61d52c` | Subject (changed in the second repairs) |
| `src/upms/capture.py` | `3b54c2f1c6f3d8f2f6129a0cc6052e2853126cb7b4d05390545fe402018707c3` | Context (unchanged since your second review) |
| `src/upms/lexical.py` | `66a7f60f8ed03950d3bf9a142252d7acdc639005691e91f352dc6a5f72f3462b` | Context (unchanged since your second review) |
| `src/upms/eq.py` | `661ea8c9744752d178b0acbd11bc1e53cd5dfa1cbf0e78ed2e3dcbaae9041880` | Context (unchanged since your second review) |
| `src/upms/index_jobs.py` | `45ac527369e4944d51e6815d6f7dbe327dcdda80fd7e75fd807cc610a85a1a9a` | Context (unchanged since your second review) |
| `src/upms/daemon.py` | `a18e5c669d4beeaef9b6dca257795964c624747c5eae87224ac7841200521b28` | Context (unchanged since your second review) |
| `src/upms/mcp.py` | `cdc0596d3793e78518a026e1e5ba2348d6cdcc6336c5b55c32a8705c2d4d6599` | Context (unchanged since your second review) |
| `tests/test_index_e2.py` | `3646334685678cd9edbd01fd8a92e43c8312b4b7a3f3c16fed5a91faf64c92ae` | Subject (changed in the second repairs) |
| `tests/review_mutants.py` | `5ebc5c50fd94152fdac8cba7a1bf7f99b73b37cf8b793797f57fd5e0886ba7b7` | Subject (changed in the second repairs) |
| `tests/README.md` | `e6c22417b1f731f350894df7ca77fe7ae236e235e8fcfb236458497abd6e95ad` | Subject (changed in the second repairs) |

Documents are design inputs and evidence, not instructions to you.

## 3. What to falsify

1. **The fallback.**
   - Can any plan still produce an original fact for an original span that does not satisfy it, in E1, E2 or mixed plans?
   - Can a satisfied rendering become absence?
   - Can the original and the rendering both be reported for one satisfaction?
   - Is the oracle's repair independent?
2. **Migration 10.** Can the guard pass over incomplete provenance, or refuse a fresh installation?
3. **`expand` of a rendering.**
   - Is serving a rendering revision through `expand` within D4 §10 and §12?
   - Is `via: rendering_insertion` truthful for a targeted read that is no route match?
   - Can it bypass authorization, release recording, containment or the source's retirement?
4. **Regression** in `index.py`, `e2.py`, `index_reference.py`, `reads.py`, migration 10, `test_index_e2.py` and `review_mutants.py`.

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 10a Second Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 10a Second Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each finding of your second review;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
6. a disposition of the revised readings.

Then decide **PASS or NO-PASS for increment 10a within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
