# UPMS Review Request: Slice 1a-core Increment 10b, Eighth Repairs (Round Nine)

25 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the round-eight test repair of increment 10b and decide as stated in §5.** The scope, authority and pending owner rulings are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md`. Claude wrote this repair; **your review is the independent one.**

## 1. What changed

**Your round-eight review was NO-PASS** on F-I10B8-A01:
- the product repair stood;
- but the round-eight regression kept the registry failure patched for the whole call and withdrew the failing candidate only afterwards;
- the restored fallback therefore refused at commit instead, and passed the same assertions.

F-I10B8-A02, nonblocking, said "before anything commits" overstated the persistence: the refusal has its ordinary size-only accounting entry.

**The repair** is in `e7a5020` on branch `upms-increment-10b10` (worktree `.dev/wt10b10`), following `24211c4`. It changes tests and documentation only; `src/upms/coordination.py` is unchanged.
- **F-I10B8-A01:** following your bounded repair, the test now wraps `_prepare_offer` and withdraws the failing candidate in the wrapper's `finally`, as soon as preparation ends, whether it returns or raises. Commit-time enumeration therefore never meets the failing candidate, so only a preparation refusal passes. The test also asserts that the refused request adds no idempotency row. Both the label and named-key branches are kept, with successful inference and the continuously readable embedding-only match.
- **F-I10B8-A02:** reading I-199 and the tests README now state your sentence:
  - no offer and no request-bound result or idempotency outcome is committed;
  - the refusal receives the ordinary size-only accounting entry;
  - a retry prepares afresh.

## 2. Results so far

- **The corrected control at `e7a5020`** (`RoundEightLabels`, `RoundSevenLabels`): 2 tests, OK.
- **`c10b_r8_failing_candidate_erases_matches` alone at `e7a5020`**, class-scoped: killed by its intended test (`tests/review_mutants_result_increment_10b_r9_r8only.md`, committed).
- **The whole suite and the other 62 `c10b` mutants at `24211c4`**, whose source is identical to `e7a5020`'s: running at the time of this request (about 312 suite tests done, no failure); their results will be recorded with your review.
- **Conditions:** a PASS is **conditional on the whole suite passing and every `c10b` mutant being killed by its intended behavioral test**.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt10b10/`, at `e7a5020`; the subject diff is `24211c4..`e7a5020``.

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
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Seventh_Repairs.md` | `db6fe8642ec7ac328738886c3937f96b0099436260ec409b0a346938f1a8f6df` | Eighth-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Seventh_Repairs_Astra_Review.md` | `829a4b83a012a04739a87a7b519596ec93d3ed9451e64273f1824b06228a7d39` | Eighth-round Astra review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `.dev/wt10b10/src/upms/README.md` | `192d1d98f0b7050af469cfe82cfefab7d31e87bd07fec65747e8e4ef00f5eb49` | Subject (changed) |
| `.dev/wt10b10/tests/README.md` | `0b7250a926dbe20279da46dbfdb4c1342d44736deaa61b3f823032a7f1fdc8f1` | Subject (changed) |
| `.dev/wt10b10/tests/review_mutants_result_increment_10b_r9_r8only.md` | `b9996c117298c3bb77b378290c5a5be23f4048d8929ec95a730e7b88e8ef079a` | Subject (new) |
| `.dev/wt10b10/tests/test_increment10b_db.py` | `119f9f7d6728df74ba0b91f681d69a9a6b88f7aacf03777777fc024b3bf18453` | Subject (changed) |
| `.dev/wt10b10/src/upms/coordination.py` | `bf63c584e94ad291a8d666c8de91a3d716b3f99aa6fdb7b612e8deda8a701494` | Context (unchanged in this round) |
| `.dev/wt10b10/src/upms/label_index.py` | `93b31b30da3b99c92b5d2956c07d22088598aaf56be07cdb779f007b0ffcfce4` | Context (unchanged in this round) |
| `.dev/wt10b10/src/upms/embedding.py` | `76a19276dd1a1301cd5e7de13021beaed92ffa192ff6a9cfa7ec14c14030d338` | Context (unchanged in this round) |
| `.dev/wt10b10/src/upms/delivery.py` | `aed574ead19c40ce5fac8af04a846d83a9257e90f3aae04838af04c9109ee6d9` | Context (unchanged in this round) |
| `.dev/wt10b10/src/upms/release.py` | `f28e60e1987fc0769d0ce933e3f5a16fa8d34d626df664f6f677043163eff3c7` | Context (unchanged in this round) |
| `.dev/wt10b10/src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` | Context (unchanged in this round) |
| `.dev/wt10b10/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in this round) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **F-I10B8-A01.** Does the corrected test now fail under the restored fallback, and pass under the repair? Is anything else left that would let a later boundary refuse in its place?
2. **F-I10B8-A02.** Is the wording now accurate?
3. **Evidence.** Do the results in §2 support the conditions?

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 10b Eighth Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of F-I10B8-A01, F-I10B8-A02 and of the carried findings;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 10b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
