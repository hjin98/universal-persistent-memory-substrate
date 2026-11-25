# UPMS Review Request: Slice 1a-core Increment 10b, Fourth Repairs (Round Five)

25 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the round-four repairs of increment 10b and decide as stated in §5.** The scope, authority and pending owner rulings are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md`. Claude wrote these repairs; **your review is the independent one.**

## 1. What changed

**Your round-four review was NO-PASS:**
- F-I10B4-A01: the capped backoff overflowed before applying its cap.
- F-I10B4-A02: the stored `stored_vector_unavailable` flag survived loss of access to the candidates that produced it.

**The repairs** are in `8db81da`, which follows `1b01831` in a new worktree `.dev/wt10b5`, branch `upms-increment-10b5`:
- **A01:**
  - the exponent is bounded before exponentiation (`least(attempts, 7)`; 30 s × 2⁷ already exceeds the 1 h cap);
  - the attempt counter is bounded too.
- **A02:**
  - population-independent reasons are released as stored: the reserve, the lane, capture priority, the deadline, the label's length;
  - `stored_vector_unavailable` is recomputed at every release over the caller's currently readable population and the named key (`_released_unevaluated`);
  - it joins the page fingerprint;
  - it is revalidated inside the release transaction;
  - a retry after revocation, or after the vectors arrive, releases the flag only if it is true now.
- **A fault Claude introduced and fixed before committing:** the first version included the flag in the page fingerprint but not in the release-time validation. Every flagged offer then reassembled until `release_unavailable`, which 8 focused tests caught. The validation now recomputes the flag the same way.
- **Tests and mutants:**
  - new tests in `RoundFourLabels`;
  - two `c10b_r4_` mutants;
  - reading I-199 updated.

**One limit of the A02 test.** It checks recomputation when vector availability changes between the first release and a retry. It does not stage a cross-scope revocation. The recomputation reads the caller's current population through the same `_open_rows` the offer uses, so revocation follows the same path.

## 2. Results so far

- **Claude's focused run at `8db81da`'s tree, over Unix sockets with the model bound:** 27 tests, OK (`RoundFourLabels`, `RoundThreeLabels`, `RoundThreeCarry`, `RoundTwoLabels`, `RoundTwoCarry`, `LabelManifest`, `CoordinationLabels`, `test_migrate`).
- **Running at `8db81da`:**
  - the whole suite alone;
  - then all 58 `c10b` mutants, class-scoped.
- **The run at `1b01831`** was stopped, superseded.
- **Conditions:** a PASS is **conditional on the whole suite passing and every `c10b` mutant being killed by its intended behavioral test**.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt10b5/`, at `8db81da`; the subject diff is `1b01831..8db81da`.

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
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `.dev/runs/s10br1/brief.md` | `7503f58f3aa00bdd78a5e3c38bcd541f715f89ff7c8f9c42e29f188b046beffd` | Claude's round-one repair brief (untracked) |
| `.dev/runs/s10br1/report.md` | `c5902f42f69302807b6efec5127a99763a75941718fb2b09feb0b0666f26c4b9` | Sol's round-one repair report (untracked) |
| `.dev/wt10b5/src/upms/README.md` | `dd013c275ef2ac1a447e3c134dea6c6bb896df3ea0ab1225f2081d0e01a9d370` | Subject (changed) |
| `.dev/wt10b5/src/upms/coordination.py` | `f48ae95fd23e59a0d83f71b057798d05d6de8e2f1bf57b934b39d3ed479fe38f` | Subject (changed) |
| `.dev/wt10b5/src/upms/label_index.py` | `93b31b30da3b99c92b5d2956c07d22088598aaf56be07cdb779f007b0ffcfce4` | Subject (changed) |
| `.dev/wt10b5/tests/README.md` | `4090d45222bbead3fa8547669fe1959031e60f2f7d03ac299636c8afe2a06bdb` | Subject (changed) |
| `.dev/wt10b5/tests/review_mutants.py` | `0561e9310f9a11ee574e00e77a56fc15d3f890582a09b1d21b032af7377faf37` | Subject (changed) |
| `.dev/wt10b5/tests/test_increment10b_db.py` | `ef17072a7346aaf8937902cf7612c9c0a3f1ad515acf860c7456ae3a84cb56ac` | Subject (changed) |
| `.dev/wt10b5/src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` | Context (unchanged in this round) |
| `.dev/wt10b5/src/upms/resources.py` | `64c075f4814f9bd064b256d768f54b093ffb045bb3a513d863b6571031cedae5` | Context (unchanged in this round) |
| `.dev/wt10b5/src/upms/keys.py` | `4fd7224591da9135522c1f20dd110148b7dbc95bbcf151c8cceee07d85db584f` | Context (unchanged in this round) |
| `.dev/wt10b5/src/upms/index.py` | `92e03972c57133fab43581c03ffcb13ea8d963199cf3260d61cb303a0a5a8f7e` | Context (unchanged in this round) |
| `.dev/wt10b5/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in this round) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **A01.** Can any arithmetic in the refusal path still fail for a reachable attempt count?
2. **A02.**
   - Can the released flag still reflect a candidate the caller cannot read now?
   - Is the validation consistent with the page across continuations?
   - Can a page now fail to release for a reason unrelated to eligibility?
3. **Tests and mutants.** Do they test what they claim?
4. **Regression** in `coordination` and `label_index`.

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 10b Fourth Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each round-four finding;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 10b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
