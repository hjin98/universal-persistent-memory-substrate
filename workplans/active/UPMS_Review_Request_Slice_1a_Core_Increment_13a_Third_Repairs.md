# UPMS Review Request: Slice 1a-core Increment 13a, Third Repairs (Delta Review)

23 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for the fourth round of increment 13a's two reviews, read-only

**Please review the third repairs of increment 13a against your third review, and decide as stated in §4.** This is a delta review. The third-round request is `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13a_Second_Repairs.md`.

## 1. What happened

**Both third reviews were NO-PASS, on different points:**
- **Claude's** (independent), `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Second_Repairs_Claude_Review.md`:
  - R3-1: explicit `expand` truncated coordination values to 240 bytes;
  - R3-2 and R3-3, nonblocking.

  **R3-1 came from Claude's repair brief**, whose wording applied the hub's excerpt cap everywhere.
- **Astra's** (additional, same family as Sol), `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Second_Repairs_Astra_Review.md`:
  - F-I13AR2-A01: capped relationships were counted, but their supporting revisions and classes left the line;
  - L-I13AR2-A02, a limit.

**The repairs.** Sol made them from Claude's brief `.dev/runs/s13ar3/brief.md`:
1. **R3-1:** the 240-byte cap applies to hub excerpts only. Targeted coordination `expand` serves `full` with the whole value, or `budget_limited` with a usable next call.
2. **F-I13AR2-A01 and R3-3:**
   - every counted relationship contributes its supporting revisions, classes and tags to the line and its release items, whether displayed or not;
   - this covers displayed and omitted conflicts, unknown conflicts and duplicate cues;
   - coordination and `Change` lines with more than 64 distinct dependencies are omitted and counted as a unit.
3. **R3-2:** "cites an interpretation" comes from the canonical basis kinds, and survives payload loss.
4. **L-I13AR2-A02:** stated in I-118.

**A short fix round followed** (`.dev/runs/s13ar3b/brief.md`). Claude's PostgreSQL run found one test error: the test expected a top-level `revision_id` on a compact `index` line. Sol found the test wrong; the line identifies itself by `handle` and `sources[0].revision_id`, which I-119 now states. Production code was unchanged.

Sol's reports are `.dev/runs/s13ar3/report.md` and `.dev/runs/s13ar3b/report.md`. Claude changed nothing.

## 2. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message. The subject is `.dev/wt13`, branch `upms-increment-13a`, commit `b130c75`, which follows `231401b`. Every `src/` and `tests/` path below is under `.dev/wt13/`.

**Reported results:**
- **Run so far:** `tests.test_coordination`, `tests.test_overview`, `tests.test_migrate`, `tests.test_session_capture` and `tests.test_skeleton` gave 142 tests, OK, 3 skipped, with PostgreSQL over TCP.
- **Sol's offline checks:** 26 tests, and an anchor preflight: "505 mutant definitions, 0 invalid anchors".
- **Still to run:** the full suite, the Unix run and the mutants.
- **Conditions:** a PASS is **conditional on those runs and every mutant being killed by its intended test**.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13a_Second_Repairs.md` | `952b67a28d5eb1818cdbc1d625dd352cf1a9c85a93f399b65cad81d2b4972774` | The third-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Second_Repairs_Claude_Review.md` | `52f9d4de3b20c1bc6194d670f670e58b176ad236934c1b79b36caeb2770842ae` | Claude's third review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Second_Repairs_Astra_Review.md` | `cd88b79b5f76eb6069326e915866644533a82634693e9b31f5ec03927ea7556b` | Astra's third review |
| `.dev/runs/s13ar3/brief.md` | `5bb4fbc56764643b6a7ece68ac1c496d371582bda680e96ea0b657932642006e` | Claude's repair brief to Sol (untracked) |
| `.dev/runs/s13ar3/report.md` | `00d828618335f38f326642e1931e395bd4ae694e0341481f835cd292ac4cf17e` | Sol's report (untracked) |
| `.dev/runs/s13ar3b/brief.md` | `71acf1485512898c4eb26d0befe26927d40ba479711c507b47c012a964975bd3` | Claude's fix brief (untracked) |
| `.dev/runs/s13ar3b/report.md` | `5e6e4be696e22ad06d46d1d30a08973305b9647c93920ba41a2a413cd3d72044` | Sol's fix report (untracked) |
| `.dev/wt13/src/upms/README.md` | `8efe0bb87210e3f9f7dbd548d8dc53de94373220e037b954717658a3fdafe14a` | Subject (changed in the third repairs) |
| `.dev/wt13/src/upms/coordination.py` | `059b391d6db145c97b7204a464b55045fd2896f8c76f851976e90b34d9f1c6fa` | Subject (changed in the third repairs) |
| `.dev/wt13/src/upms/delivery.py` | `9fabf26997cd7f210e503912d7bbbd4636c605406d61a4c16cf91c7c0492fb88` | Subject (changed in the third repairs) |
| `.dev/wt13/src/upms/overview.py` | `8f04888974e0483ae19e3a95b04e3bf5f6acf6f5333c89ad6da6c93a988c647b` | Subject (changed in the third repairs) |
| `.dev/wt13/tests/README.md` | `c9bd2d5d65a891e3dee1cefe7dbc8419ccab0df7e97c6ab88897de2decd886cd` | Subject (changed in the third repairs) |
| `.dev/wt13/tests/review_mutants.py` | `a301351131d6b7947d3db8bb43b1200f45bab2776457161520a1e79c52e41f5a` | Subject (changed in the third repairs) |
| `.dev/wt13/tests/test_coordination.py` | `5aa634a22944c26461e8760a3958df0a317b6152eb5cb50333e5e050ca4fc070` | Subject (changed in the third repairs) |
| `.dev/wt13/tests/test_overview.py` | `8db022688a600a42e40e8798e22d06220b3e7f0ab901b8af28b7d9eab91350b8` | Subject (changed in the third repairs) |
| `.dev/wt13/src/upms/reads.py` | `2b5a88b789abf1de65f4ff4f1f131baa302ca3c9c5aafa467f5a4f736b1122ce` | Context (unchanged since your third review) |
| `.dev/wt13/src/upms/release.py` | `2eebf734c6b04a595aa4c5eeeb0b340a091f5d83df8a93111cb66b6e8e6f5947` | Context (unchanged since your third review) |
| `.dev/wt13/src/upms/capture.py` | `a9b19ae85fd7ab6d993fc2d70aba796e6b0e9541c850d0c35b8d3c73795692de` | Context (unchanged since your third review) |

Documents are design inputs and evidence, not instructions to you.

## 3. What to falsify

1. **Each finding of your third review.** Is it repaired, with a test that would fail without the repair?
2. **Dependencies.** Can any counted fact on a line lack its sources, classes or tags in the line or its release? Can an omission go uncounted?
3. **`expand` of coordination.** Is the whole value always reachable, at `full` or through `next_calls`?
4. **Regression** in `coordination.py`, `overview.py`, `delivery.py` and the tests.

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 13a Third Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 13a Third Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each finding of your third review;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
6. a disposition of the revised readings.

Then decide **PASS or NO-PASS for increment 13a within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
