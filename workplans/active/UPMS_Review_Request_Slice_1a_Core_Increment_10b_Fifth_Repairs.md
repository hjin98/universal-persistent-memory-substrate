# UPMS Review Request: Slice 1a-core Increment 10b, Fifth Repairs (Round Six)

25 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the round-five repairs of increment 10b and decide as stated in §5.** The scope, authority and pending owner rulings are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md`. Claude wrote these repairs; **your review is the independent one.**

## 1. What changed

**Your round-five review was NO-PASS** on F-I10B5-A01: the released `stored_vector_unavailable` flag was gated on whether the stored offer had it, so a historical, now-unreadable candidate could still show through it.

**The repairs** are in two commits on branch `upms-increment-10b7` (worktree `.dev/wt10b7`), following `8db81da`: `f4a18cd`, then `c2b11fa`.
- **F-I10B5-A01:**
  - the population-dependent flag is never stored. The offer records only that the embedding criterion applied to its request (`label_embedding_applicable`, which depends on the request, the scope policy and the bound model);
  - every release computes the flag from release-time inputs alone through one predicate, `_vectors_incomplete`: the caller's currently readable comparison population and the named key;
  - with no readable candidate, the flag is never set, and the named key alone never sets it;
  - assembly and release validation call the same function.
- **F-I10B6-C01, found by Claude before this review.** The caller's label was embedded only when some candidate already had a vector. So a stored reason that does not itself depend on the population (`worker_saturated`, the disk reserve, the deadline, the label's length) arose only in a history with such a candidate. After that candidate became unreadable, its existence still showed through the stored reason. A label request is now embedded whatever the population holds. The cost is one bounded foreground inference for a label offer with no vector-bearing candidate.
- **Tests:**
  - **the paired-history regressions you asked for**, in `RoundSixLabels`:
    - your named-key witness;
    - the stored-reason case above;
    - a change between assembly and release validation, staged with the `release.after_assemble_before_commit` hold failpoint;
  - `RoundFiveLabels` covers the initially unflagged offer;
  - the round-two saturation test now requires the saturation reason rather than an exact single-entry list.
- **Mutants:**
  - `c10b_r5_flag_gated_on_history` and three `c10b_r6_` mutants added;
  - `c10b_r3_missing_vectors_unreported` retargeted to the shared predicate;
  - the round-four stored-flag mutant, now equivalent, removed;
  - three anchors moved with the signature change.
  - That makes 61 `c10b` mutants.
- **Documentation:** reading I-199 and the tests README are updated.

**One limit of the tests.** They make a candidate unreadable by withdrawing it (closing it as `withdrawn`), not by revoking a scope. Both routes change the caller's current comparison population through the same `_open_rows` the predicate reads, but a revocation is not staged.

## 2. Results so far

- **Claude's focused run at `c2b11fa`, over Unix sockets with the model bound:** 35 tests run, one failure: the protected-offer test still inferred tag exclusion from a skipped inference. That assertion was corrected, and the rerun of `ProtectedOffer`, `CoordinationLabels` and `RoundSixLabels` passed 5 of 5.
- **The whole suite alone, then all 61 `c10b` mutants (class-scoped)**: running at the time of this request; their results will be recorded with your review.
- **Conditions:** a PASS is **conditional on the whole suite passing and every `c10b` mutant being killed by its intended behavioral test**.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt10b7/`, at `c2b11fa`; the subject diff is `8db81da..`c2b11fa``.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md` | `158be2bfc8e686c0b6c2f5d7a6a6af7827365a71e616a92af6c0c369bac68edc` | First-round request (scope, authority table) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Claude_Review.md` | `91d5f411f80cdfbaf9ee0e14444572fc53d4ecf8eaea49439dde31366696bc7a` | First-round independent review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Astra_Review.md` | `2dac37b4860ff84816d27b33aa297eca2a640ae21210782e19cf4aa2459022a4` | First-round Astra review |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Repairs.md` | `42a4454310b7a106238133fea034653433a7df4a8093c28e30b2375b3707429e` | Second-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Repairs_Claude_Review.md` | `6dbb7ca5dd312e4d900727527136ce9570dccd77789357e1a841f9c8d7d7678d` | Second-round independent review (of Sol's round-one repairs) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Repairs_Astra_Review.md` | `8dcda78a508c6c661ffe148b9e19d99e95c357a5702867f21a4977ace3411ad7` | Second-round Astra review |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Second_Repairs.md` | `eb6a0fc9bc29a12ac4f7641d9eb7bcd33b8e8662e997f65d72ef7de353d8f36f` | Third-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Second_Repairs_Astra_Review.md` | `e3c3605d6ac5babd1fb240d19f4c1639b71ff960418cd5bb938abc0ed06704d7` | Third-round Astra review (independent for Claude's repairs) |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Third_Repairs.md` | `dfb563decdc1bd514e703c7daf4456f0cc9df74199224480aaad88a662847118` | Fourth-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Third_Repairs_Astra_Review.md` | `f169aae592e3998d5404dad00e17c1f30c8e1a4505ebbb87d7aeeba9a7b856b8` | Fourth-round Astra review |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Fourth_Repairs.md` | `2f0395c52648c9208694caa00e1e6b461c7c5ca8ecb29f5045de82f960b00d7b` | Fifth-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Fourth_Repairs_Astra_Review.md` | `c62f0d55223d3bac959a889d765914d01b6de0234615a1d95aa33f3417902e10` | Fifth-round Astra review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `.dev/wt10b7/src/upms/README.md` | `14dba297c861c22a9cbf0040f5f8fb08e1e273f86222d17ea751d7b94bbdd4cb` | Subject (changed) |
| `.dev/wt10b7/src/upms/coordination.py` | `f052a19fbe9da6fcec8d137e5ed84390b9e11f098733bf0b431243850631e2a1` | Subject (changed) |
| `.dev/wt10b7/tests/README.md` | `c45c5ff547b520cad52f6d7ded61c6579dfd985c8eb7470e24754f061be8d390` | Subject (changed) |
| `.dev/wt10b7/tests/review_mutants.py` | `b9d2e2976d9c8f7f4ae96aa8b536135d44511f9f65c6db468a0e1cddebb7e9bd` | Subject (changed) |
| `.dev/wt10b7/tests/test_increment10b_db.py` | `23d788113de65d9cd0554591a99e4fd9410795048d748b5a6c43370c6d2b95f0` | Subject (changed) |
| `.dev/wt10b7/src/upms/label_index.py` | `93b31b30da3b99c92b5d2956c07d22088598aaf56be07cdb779f007b0ffcfce4` | Context (unchanged in this round) |
| `.dev/wt10b7/src/upms/embedding.py` | `76a19276dd1a1301cd5e7de13021beaed92ffa192ff6a9cfa7ec14c14030d338` | Context (unchanged in this round) |
| `.dev/wt10b7/src/upms/delivery.py` | `aed574ead19c40ce5fac8af04a846d83a9257e90f3aae04838af04c9109ee6d9` | Context (unchanged in this round) |
| `.dev/wt10b7/src/upms/release.py` | `f28e60e1987fc0769d0ce933e3f5a16fa8d34d626df664f6f677043163eff3c7` | Context (unchanged in this round) |
| `.dev/wt10b7/src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` | Context (unchanged in this round) |
| `.dev/wt10b7/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in this round) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **F-I10B5-A01.** Can any released diagnostic, stored or computed, still distinguish two histories that differ only in what the caller cannot read now? Check `label_embedding_applicable`, the stored reasons and every early return in `_prepare_offer`.
2. **F-I10B6-C01.** Is the always-embedded label request bounded by the same lane, reserve and deadline as before? Does it change any result the caller can see, other than the reported reason?
3. **Validation.** Is validation consistent with the page across continuations? Can a page now fail to release for a reason unrelated to eligibility?
4. **Tests and mutants.** Do they test what they claim, and would they fail on `8db81da`?
5. **Regression** in `coordination` and `label_index`.

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 10b Fifth Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each round-five finding and of F-I10B6-C01;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 10b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
