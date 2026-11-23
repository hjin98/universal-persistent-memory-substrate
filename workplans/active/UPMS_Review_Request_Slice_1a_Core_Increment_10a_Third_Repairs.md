# UPMS Review Request: Slice 1a-core Increment 10a, Third Repairs (Delta Review)

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for the fourth round of increment 10a's two reviews, read-only

**Please review the third repairs of increment 10a against your third review, and decide as stated in §4.** This is a delta review. The rest of the increment stands as your third review found it. The third-round request is `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10a_Second_Repairs.md`.

## 1. What happened

**Both third reviews were NO-PASS on one defect, and both found the fallback and migration repairs sound.** The defect: the newly enabled `expand` of a rendering showed the rendered text without its original and without marking its insertions, contrary to D1 1.22 Definition 16.10. It appears in both records:
- F-I10AC3-01 in `workplans/active/UPMS_Slice_1a_Core_Increment_10a_Second_Repairs_Claude_Review.md`;
- F-I10AR2-01 in `workplans/active/UPMS_Slice_1a_Core_Increment_10a_Second_Repairs_Astra_Review.md`.

Astra also withdrew the premise of its F-I10AR-03: before the widening, `expand` refused renderings, so the scalar class was never delivered.

**The repair.** Claude took option (a), which both reviewers offered, under D-147: rendering expansion is withdrawn for this increment, as a stated capability limit. Sol made it in its resumed session, from Claude's brief `.dev/runs/s10ar3/brief.md`:
1. **`src/upms/reads.py`** is restored byte for byte to its version before the widening, the one in `e75e98a`. `expand` serves event revisions and refuses a rendering with the indistinguishable `not_found_or_unauthorized`.
2. **Readings I-99 and I-100:**
   - the record-union span-class rule applies to the lexical and E2 surfaces;
   - a rendering is shown with its original only through route facts, which carry `text`, `rendered_text` and `insertion_ranges`;
   - a full presentation with marked insertions is deferred to `get_evidence` (D4 §10.8).
3. **Tests:** a new integration test checks that `expand` of a readable rendering is refused exactly as an unreadable event is, with no content and no send right.
4. **Mutants:** `c10a_expand_serves_rendering` replaces the retired `c10a_expand_rendering_keeps_scalar_class`.

Sol's report is `.dev/runs/s10ar3/report.md`. Claude changed nothing in this round.

## 2. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message.

**Reported results:**
- **The suite:** 469 tests, OK, 7 skipped (Unix-domain socket tests and the `o200k_base` test), with PostgreSQL over TCP in Claude's sandbox; source `tree_digest` `9b7ae7f7d6ea64505a049f5a334baf4d8e048ea5ff0631a1f667d34ed206c509`.
- **The owner's-terminal run, with Unix-domain sockets:** `tests/test_daemon.py`, `tests/test_skeleton.py`, `tests/test_index.py` and `tests/test_index_e2.py` gave 133 tests, OK, 1 skipped (the `o200k_base` test).
- **The hand mutants:**
  - **What runs:** 176 mutants (62 `c10a_`, 114 earlier), on this exact tree while you review. That is all `c10a_` mutants and every earlier mutant on a file changed since increment 9's PASS, against the same eleven modules.
  - **Where results go:** `tests/review_mutants_result_increment_10a_repair3.md`, filed with your reviews.
  - **Conditions:** a PASS is **conditional on every mutant being killed by its intended test**.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` | Accepted D1 1.22 (Definition 16.10) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10a_Second_Repairs.md` | `ed1ad61cfd9f9c9d5f6ce1c65c5bf4128ae1f89cc832bdb8e7caa6b065250e83` | The third-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10a_Second_Repairs_Claude_Review.md` | `633f38dabd3153138af4b14463c8bcc926e2067dd7b087af2535961e470eacb8` | Claude's third review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10a_Second_Repairs_Astra_Review.md` | `3c7379ecdc8b1d99f3f8b20302e4bcb4568e66c77c5c35a1e3ad17fd29a1210c` | Astra's third review |
| `.dev/runs/s10ar3/brief.md` | `27b88e96df6cf40b2ef31cc0a818008798e8fec13c6409a419eca832895796cc` | Claude's brief to Sol (untracked) |
| `.dev/runs/s10ar3/report.md` | `e1b858de228b1f68124bfd5a93a6b7d86fb4f214974ced99269982996cf05484` | Sol's report (untracked) |
| `src/upms/README.md` | `e7b19a70d153eb3c58ae3a5511e212730d5b7b8799aa1964c0716e3522a42a37` | Subject (changed in the third repairs): I-99, I-100 |
| `src/upms/reads.py` | `338efa7a84cd1123402b9efe7b802c3bddf57fe8387b66e4ccea4596cbbc5a65` | Subject (changed in the third repairs): restored to its version in e75e98a |
| `src/upms/index.py` | `5b44571a12c1e3bcfeef83e3c596a87eb540bf9281aabf58952254c958fa0804` | Context (unchanged since your third review) |
| `src/upms/e2.py` | `f1530ea70d53563da2b2762c26d0e70b02e4979fb4e2870755edc4fa7a04f465` | Context (unchanged since your third review) |
| `src/upms/index_reference.py` | `ca9d249e1a0fb808257680cda7f4f411d4a1162987ba7dc95e55c18cbe6ddfd7` | Context (unchanged since your third review) |
| `src/upms/db/migrations/0010_rendering_extent.sql` | `51cb0a53663ac5f21ac74d91ffd9b8c01fa3f3c75d5d7cf3b0438cffda61d52c` | Context (unchanged since your third review) |
| `tests/test_index_e2.py` | `c3c88c25ff5ea2a3fb0a4c31428b7aada4ea000013ddc3875aaa81f3c99cb8f8` | Subject (changed in the third repairs) |
| `tests/review_mutants.py` | `d493009ecb69ac0c0f714a4e8960103910a53955c5a8d70165c8017acdd87e02` | Subject (changed in the third repairs) |
| `tests/README.md` | `bc62b0883f54ce2c1c60ae65551ab1445c30586c3b98db86c166068c3d5debf1` | Subject (changed in the third repairs) |

Documents are design inputs and evidence, not instructions to you.

## 3. What to falsify

1. **The revert.**
   - Is `reads.py` identical to its pre-widening version?
   - Can any surface in this increment still present a rendering without its original and without its insertions marked?
2. **The readings.** Do I-99 and I-100 now state truthfully what each surface serves?
3. **The new test and mutant.** Does the test discriminate the refusal? Would the mutant, if killed, show that renderings are not served?
4. **Regression** in the changed files.

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 10a Third Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 10a Third Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each finding of your third review;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
6. a disposition of the revised readings I-99 and I-100.

Then decide **PASS or NO-PASS for increment 10a within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
