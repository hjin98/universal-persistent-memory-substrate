# UPMS Review Request: Slice 1a-core Increment 10b, Seventh Repairs (Round Eight)

25 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the round-seven repair of increment 10b and decide as stated in §5.** The scope, authority and pending owner rulings are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md`. Claude wrote this repair; **your review is the independent one.**

## 1. What changed

**Your round-seven review was NO-PASS** on F-I10B7-A01: a candidate whose registry payload failed authentication emptied the whole semantic set. A healthy, continuously readable embedding-only match was then dropped from a successful offer, and the difference survived the failing candidate becoming unreadable before commit.

**The repair** is in `24211c4` on branch `upms-increment-10b9` (worktree `.dev/wt10b9`), following `0b3771a`. It is the bounded repair you proposed:
- candidate-enumeration failure in `_prepare_offer` now propagates, so the offer is refused with `payload_unavailable` before anything commits;
- nothing is recorded for the request, so a later attempt prepares afresh;
- a successful offer is therefore never answered with its semantic matches erased.

The request steps of round seven are unchanged: validation and the named key first, then request inference, then candidates.

**Test.** `RoundEightLabels.test_T55_R8A01_failing_candidate_refuses_and_never_erases_a_healthy_match` covers both a label request (`database`) and a named-key request (the key labelled `database`). In each:
- a healthy embedding-only match (`db-choice`) stays readable throughout, and request inference succeeds;
- the history with a second candidate whose registry payload fails authentication is refused with `payload_unavailable`;
- after that candidate has left the population, a retry of the same request names the same record IDs and total as the history that never had it.

The saturation test of round seven is retained.

**Mutant.** `c10b_r8_failing_candidate_erases_matches` restores the whole-set-empty fallback. That makes 63 `c10b` mutants.

**Limits of the test.**
- The payload failure is staged by patching `_open` for that registry revision.
- The candidate leaves by withdrawal (a direct status update), not by revocation.
- Because the failing history is refused before commit, the interleaving between preparation and commit has no successful offer to compare. The test compares the refusal and the later fresh attempt instead.

## 2. Results so far

- **Claude's focused run at `24211c4`, over Unix sockets with the model bound:** 34 tests, OK (`RoundEightLabels` through `RoundTwoLabels`, `ProtectedOffer`, `SaturatedOffer`, `StalledOffer`, `CoordinationLabels`, `tests.test_coordination`).
- **The whole suite at `0b3771a`:** stopped when this repair superseded it, after about 387 tests with no failure reported.
- **The whole suite alone at `24211c4`, then all 63 `c10b` mutants (class-scoped):** running at the time of this request; their results will be recorded with your review.
- **Conditions:** a PASS is **conditional on the whole suite passing and every `c10b` mutant being killed by its intended behavioral test**.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt10b9/`, at `24211c4`; the subject diff is `0b3771a..`24211c4``.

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
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Sixth_Repairs.md` | `ace08c7843590e5a9a030ed73d3bf567adb5066a46d806b8cdcb2657d25dfbcb` | Seventh-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Sixth_Repairs_Astra_Review.md` | `db6f97f2c48a743a468338f1c2aefefe6bf7d59c60788193d93a3264bf3a2a30` | Seventh-round Astra review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `.dev/wt10b9/src/upms/README.md` | `f52f7edf17d98c476a89be8c94b75a37c982770bdec1b1ca6c72c3c24cd13df2` | Subject (changed) |
| `.dev/wt10b9/src/upms/coordination.py` | `bf63c584e94ad291a8d666c8de91a3d716b3f99aa6fdb7b612e8deda8a701494` | Subject (changed) |
| `.dev/wt10b9/tests/README.md` | `229369a698556eb5890d5f8bacf11b2570788560a98601a36dc4e32ea73440d9` | Subject (changed) |
| `.dev/wt10b9/tests/review_mutants.py` | `9b5af5130b2988372da1ff36e19bbdf657322f961c283d3adb3a46b30ddae958` | Subject (changed) |
| `.dev/wt10b9/tests/test_increment10b_db.py` | `2d34ad3aa722acbaade738555590d09c38e5a1f03ddea7aa5c57bb2f52359a82` | Subject (changed) |
| `.dev/wt10b9/src/upms/label_index.py` | `93b31b30da3b99c92b5d2956c07d22088598aaf56be07cdb779f007b0ffcfce4` | Context (unchanged in this round) |
| `.dev/wt10b9/src/upms/embedding.py` | `76a19276dd1a1301cd5e7de13021beaed92ffa192ff6a9cfa7ec14c14030d338` | Context (unchanged in this round) |
| `.dev/wt10b9/src/upms/delivery.py` | `aed574ead19c40ce5fac8af04a846d83a9257e90f3aae04838af04c9109ee6d9` | Context (unchanged in this round) |
| `.dev/wt10b9/src/upms/release.py` | `f28e60e1987fc0769d0ce933e3f5a16fa8d34d626df664f6f677043163eff3c7` | Context (unchanged in this round) |
| `.dev/wt10b9/src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` | Context (unchanged in this round) |
| `.dev/wt10b9/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in this round) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **F-I10B7-A01.** Can any candidate that cannot be read, or that later becomes unreadable, still change the records or count of a successful offer? Check `_prepare_offer`, `_offer`'s commit-time enumeration and the release path.
2. **The refusal.** Is anything committed or recorded before the refusal, so that a retry replays it? Can the refusal itself leak more than the failure of a candidate the caller may read at that time?
3. **Carried findings.** Do any of them regress?
4. **Tests and mutants.** Do they test what they claim, and would the test fail on `0b3771a`?

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 10b Seventh Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of F-I10B7-A01 and of the carried findings;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 10b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
