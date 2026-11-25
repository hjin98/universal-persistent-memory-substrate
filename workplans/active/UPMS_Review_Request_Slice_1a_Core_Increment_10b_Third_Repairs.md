# UPMS Review Request: Slice 1a-core Increment 10b, Third Repairs (Round Four)

25 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the round-three repairs of increment 10b and decide as stated in §5.** The scope, authority and pending owner rulings are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md`. Claude wrote these repairs, as it did the last round's; **your review is the independent one.**

## 1. What changed

**Your round-three review was NO-PASS:**
- F-I10B3-A01 (High): MERGE kept decrypted prior vectors beyond their lease.
- A02 (Medium): one transient inference failure permanently disabled a label.
- A03 (Low): missing stored vectors suppressed the criterion without reporting it.

**The repairs** are in `1b01831`, which follows `71a0a36` in a new worktree `.dev/wt10b4`, branch `upms-increment-10b4`:
- **A01:** a MERGE streams each carried vector from decryption to re-sealing, under the prior key's lease. Builders keep only sealed bytes, so no plaintext copy outlives that lease.
- **A02:**
  - only permanent refusals are terminal: input too long, an unreadable `key`, or a failed `integrity` check;
  - a transient `embedding_inference` failure gets `retry_after`, under exponential backoff from 30 s capped at 1 h;
  - later labels proceed meanwhile, and a later success replaces the failure row;
  - migration 22, unreleased, is extended with `retry_after` and `attempts`.
- **A03:** when a readable candidate, or the named key, has no stored vector (pending or refused), the offer reports `criteria_unevaluated` with `stored_vector_unavailable`, without counts or names.
- **Tests and mutants:**
  - new tests in `RoundThreeLabels` and `RoundThreeCarry`. The A01 test holds weak references to every carried vector and requires them all dead when the MERGE embeds its first new input;
  - three `c10b_r3_` mutants;
  - one assertion in the round-two R04 test adjusted for the shared database: it now requires that a free lane is never reported as saturated;
  - reading I-199 updated.

## 2. Results so far

- **Claude's focused run at the round-three tree, over Unix sockets with the model bound:** 25 tests, OK (`RoundThreeLabels`, `RoundThreeCarry`, `RoundTwoLabels`, `RoundTwoCarry`, `LabelManifest`, `CoordinationLabels`, `test_migrate`).
- **Running at `1b01831`:**
  - the whole suite alone;
  - then all 56 `c10b` mutants, class-scoped.
- **The run at `71a0a36`** was stopped, superseded.
- **Conditions:** a PASS is **conditional on the whole suite passing and every `c10b` mutant being killed by its intended behavioral test**.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt10b4/`, at `1b01831`; the subject diff is `71a0a36..1b01831`.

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
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `.dev/runs/s10br1/brief.md` | `7503f58f3aa00bdd78a5e3c38bcd541f715f89ff7c8f9c42e29f188b046beffd` | Claude's round-one repair brief (untracked) |
| `.dev/runs/s10br1/report.md` | `c5902f42f69302807b6efec5127a99763a75941718fb2b09feb0b0666f26c4b9` | Sol's round-one repair report (untracked) |
| `.dev/wt10b4/src/upms/README.md` | `9f558752f314b6a71bffa221cb43e332d092da004a47181144c18ac85a8f8775` | Subject (changed) |
| `.dev/wt10b4/src/upms/coordination.py` | `e3a59d74cba196f2925aba6d51ebec0faa843b6868e2bcbf147111936dbcb6b5` | Subject (changed) |
| `.dev/wt10b4/src/upms/db/migrations/0022_label_outcomes.sql` | `6ced5b71390bb058423dbae2b6a7abdf41724a3a0df15006d2ed14984bb556dd` | Subject (changed) |
| `.dev/wt10b4/src/upms/label_index.py` | `400aa0955c0de8070b8526e6496c28fd9bd77e708a939e3ef9417dd3c6a76935` | Subject (changed) |
| `.dev/wt10b4/src/upms/worker.py` | `d2dddf23b0febb92595c1d239e444325a0e6f406477537f4cc2e753cc21b087f` | Subject (changed) |
| `.dev/wt10b4/tests/README.md` | `53ab87c62994d168fca6273868d7c98d6a494c050f9ca49e657b29f8fe61f977` | Subject (changed) |
| `.dev/wt10b4/tests/review_mutants.py` | `ac1c58ccbb0df3ad7b608c6a61d02a98894a7ab2f84b71a998e2f0341ddbec0c` | Subject (changed) |
| `.dev/wt10b4/tests/test_increment10b_db.py` | `10677a142d7a40530564fdf879a0798ab193ea5cec8a2925ddde5a61a998949b` | Subject (changed) |
| `.dev/wt10b4/src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` | Context (unchanged in this round) |
| `.dev/wt10b4/src/upms/resources.py` | `64c075f4814f9bd064b256d768f54b093ffb045bb3a513d863b6571031cedae5` | Context (unchanged in this round) |
| `.dev/wt10b4/src/upms/keys.py` | `4fd7224591da9135522c1f20dd110148b7dbc95bbcf151c8cceee07d85db584f` | Context (unchanged in this round) |
| `.dev/wt10b4/src/upms/index.py` | `92e03972c57133fab43581c03ffcb13ea8d963199cf3260d61cb303a0a5a8f7e` | Context (unchanged in this round) |
| `.dev/wt10b4/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in this round) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **A01.** Can any decrypted carried vector, its backing bytes or the prior key outlive the prior lease? Is the `embedding_carry` classification kept?
2. **A02.**
   - Can a transient failure still become permanent?
   - Can retries become unbounded, or starve other labels?
   - Can a permanent refusal be retried?
   - Does success clear the reason?
3. **A03.** Is the report truthful and content-free, with no hidden keys or counts revealed?
4. **Tests and mutants.** Do they test what they claim? Is the adjusted R04 assertion still discriminating?
5. **Regression** in `worker`, `label_index`, `coordination` and migration 22.

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 10b Third Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each round-three finding;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 10b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
