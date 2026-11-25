# UPMS Review Request: Slice 1a-core Increment 10b, Sixth Repairs (Round Seven)

25 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the round-six repair of increment 10b and decide as stated in §5.** The scope, authority and pending owner rulings are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md`. Claude wrote this repair; **your review is the independent one.**

## 1. What changed

**Your round-six review was NO-PASS** on F-I10B6-A01: a candidate whose registry payload failed authentication raised during candidate enumeration, before request inference. The outer handler then reset the request's facts (no reason, not applicable), so the stored saturation reason depended on a candidate the caller could no longer read.

**The repair** is in `0b3771a` on branch `upms-increment-10b8` (worktree `.dev/wt10b8`), following `c2b11fa`. `_prepare_offer` now runs in three steps:
1. **Request validation and the named key**, in one read snapshot. A failure here is about the request itself (its fields, the caller's rights in the writing scope, the policy, idempotency, the named key) and resets as before.
2. **Request inference** for a label, with the same disk reserve, lane and deadline. Its reason is stored with `applicable: True`.
3. **Candidate enumeration**, in a second snapshot, only after every request-local fact is settled. A candidate that cannot be read leaves only the semantic matches empty. The request facts stand, and coverage is computed at release over the caller's eligible population. A still-readable failing candidate is met again there, and it fails the release as `payload_unavailable` as it did before. You treated that as a coverage limit.

**Test.** `RoundSevenLabels.test_T55_R7A01_unreadable_candidate_does_not_decide_the_stored_request_reason` is the paired-history regression you asked for:
- under lane saturation, one offer is prepared while a candidate's registry payload fails authentication;
- the candidate leaves the comparison population after preparation and before the offer commits;
- another offer is prepared with no candidate;
- both store and release the same `worker_saturated` reason.

**Mutants.**
- `c10b_r7_candidate_failure_resets_request` restores the exception-driven reset before inference.
- `c10b_r6_request_vector_gated_on_population` and `c10b_r2_offer_ignores_disk_reserve` are re-anchored to the new layout.
- That makes 62 `c10b` mutants.

**Limits of the test.**
- The payload failure is staged by patching `_open` for that registry revision.
- The interleaving is staged by wrapping `_prepare_offer`, so the change happens between preparation and commit.
- The candidate leaves the population by being withdrawn (a direct status update), not by a revoked scope. You noted this limit for the round-six tests too.

## 2. Results so far

- **Claude's focused run at `0b3771a`, over Unix sockets with the model bound:** 33 tests, OK (`RoundSevenLabels`, `RoundSixLabels`, `RoundFiveLabels`, `RoundFourLabels`, `RoundTwoLabels`, `ProtectedOffer`, `SaturatedOffer`, `StalledOffer`, `CoordinationLabels`, `tests.test_coordination`).
- **The whole suite at `c2b11fa`**, the previous tip: stopped before completion when this repair superseded it, with no failure reported by then.
- **The whole suite alone at `0b3771a`, then all 62 `c10b` mutants (class-scoped):** running at the time of this request; their results will be recorded with your review.
- **Conditions:** a PASS is **conditional on the whole suite passing and every `c10b` mutant being killed by its intended behavioral test**.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt10b8/`, at `0b3771a`; the subject diff is `c2b11fa..`0b3771a``, and `8db81da..c2b11fa` is the round you reviewed last.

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
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Fifth_Repairs.md` | `dce826cccbd1cb93b9d22e056ddb5023a95f511b7bc891fe62bcaeb74e102171` | Sixth-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Fifth_Repairs_Astra_Review.md` | `fe57fc1b33e3aa8e368daa49ea020a10484ede7289d5091aae2d0c7260aa95a6` | Sixth-round Astra review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `.dev/wt10b8/src/upms/README.md` | `8c45e816d5aeda171e98abb485ed60b7e0497a0d1cddf38f29e9b8382c61e62f` | Subject (changed) |
| `.dev/wt10b8/src/upms/coordination.py` | `d5567fdaaeb8f73767bb534fbb268ed66cf4516f0ae66db803431d5d37ae277b` | Subject (changed) |
| `.dev/wt10b8/tests/README.md` | `e26099d0f2724d4fa4f44fb3b6372e94f6c0efd37e054aafc1df7b0205c23b1b` | Subject (changed) |
| `.dev/wt10b8/tests/review_mutants.py` | `2c06ef6f000828f510ca842f61a4a3ae7ab829587ef6f705f13b340ebf33d9f9` | Subject (changed) |
| `.dev/wt10b8/tests/test_increment10b_db.py` | `fa9367b8e1a36daa65b75013de4b982ba42fa4b8a0ec54cedf143714b734b3b0` | Subject (changed) |
| `.dev/wt10b8/src/upms/label_index.py` | `93b31b30da3b99c92b5d2956c07d22088598aaf56be07cdb779f007b0ffcfce4` | Context (unchanged in this round) |
| `.dev/wt10b8/src/upms/embedding.py` | `76a19276dd1a1301cd5e7de13021beaed92ffa192ff6a9cfa7ec14c14030d338` | Context (unchanged in this round) |
| `.dev/wt10b8/src/upms/delivery.py` | `aed574ead19c40ce5fac8af04a846d83a9257e90f3aae04838af04c9109ee6d9` | Context (unchanged in this round) |
| `.dev/wt10b8/src/upms/release.py` | `f28e60e1987fc0769d0ce933e3f5a16fa8d34d626df664f6f677043163eff3c7` | Context (unchanged in this round) |
| `.dev/wt10b8/src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` | Context (unchanged in this round) |
| `.dev/wt10b8/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in this round) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **F-I10B6-A01.** Can any candidate, readable or not at release, still decide whether the criterion applied, or which request reason is stored? Check every return in `_prepare_offer` and what each depends on.
2. **Step 1.** Is any fact in the first snapshot population-dependent? The named key is the request's own input.
3. **Release.** Is the release-time behavior unchanged for a still-readable failing candidate, and is that limit acceptable as stated?
4. **Tests and mutants.** Do they test what they claim, and would the test fail on `c2b11fa`?
5. **Regression** in `coordination`.

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 10b Sixth Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of F-I10B6-A01 and of the carried findings;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 10b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
