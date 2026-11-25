# UPMS Review Request: Slice 1a-core Increment 10b, Second Repairs (Round Three)

25 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the round-two repairs of increment 10b and decide as stated in §5.** The scope, authority and pending owner rulings are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md`.

**Authorship has changed.**
- GPT-6.2 Sol (OpenAI) wrote increment 10b and its round-one repairs.
- **Claude (Anthropic, Opus 5.5) wrote this round's repairs.** The owner asked Claude to implement, and Codex to review, until 28 November.
- **For this round's repairs, your review is the independent one.** Claude reviews no Claude-written code as independent.

## 1. What changed

**The round-two reviews were both NO-PASS:**
- **The independent Claude review:**
  - F-C10B-R01 (High): a label the model cannot take made the background label job retry it forever, which stalled stored-label embedding across the tenant and added canonical rows every 0.5 s;
  - R02 (Medium): carry-forward made A unrecoverable from one damaged prior body, and an explicit rebuild no longer re-embedded;
  - R03 (Medium): a MERGE doomed to exceed the cap was attempted on every poll;
  - R04 (Low): a skipped embedding criterion went unreported.
- **Astra:**
  - F-I10BR-A01 (= R01);
  - A02 (= R02);
  - A03 (Medium): foreground label inference bypassed the disk reserve;
  - A04 (Low): the challenge texts contradicted the repaired behavior.

**The repairs** are in `71a0a36`, in a new worktree `.dev/wt10b3`, branch `upms-increment-10b3`, from `48535e6`. Claude wrote them:
- **R01/A01:** a stored label the model cannot take gets one terminal outcome:
  - a `failed` processing row with its reason in `output_coverage`;
  - a `serving.a_label` row with a `reason` in place of the vector (migration 22);
  - it is never selected again;
  - the model is loaded before any manifest is committed.
- **A03:** the foreground offer checks the disk reserve before caller-label inference.
- **R04:** when the embedding criterion is not evaluated, the stored offer and its released page carry `criteria_unevaluated`, with a content-free reason.
- **R02:**
  - only a scheduled MERGE carries vectors forward;
  - an explicit REBUILD re-embeds from canonical text (D4 §9.5);
  - a MERGE whose carried body cannot be read or verified fails with `embedding_carry`, and the scheduler then runs a REBUILD.
- **R03:** a MERGE whose carried bodies already exceed the cap is refused in `_begin_a`, before any manifest, attempt or key is committed.
- **A04:** the SC-I10B-01 and SC-I10B-04 paragraphs describe the repaired behavior; reading I-199 records this round.
- **Tests:**
  - six `c10b_r2_` mutants;
  - new tests in `RoundTwoLabels` and `RoundTwoCarry`;
  - the round-one C03 test now covers MERGE only, with the reversed REBUILD expectation in its own test.

## 2. Results so far

- **Claude's focused run at `71a0a36`, over Unix sockets with the model bound:**
  - 46 tests;
  - one failure in Claude's own new REBUILD test, which assumed an empty shared database; it was fixed before the commit;
  - then the carry class: 3 tests, OK.
- **Running at `71a0a36`:**
  - the whole suite alone;
  - then all 53 `c10b` mutants, class-scoped.
- **The superseded run at `48535e6`** was stopped.
- **Conditions:** a PASS is **conditional on the whole suite passing and every `c10b` mutant being killed by its intended behavioral test**.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt10b3/`, at `71a0a36`; the subject diff is `48535e6..71a0a36`.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md` | `158be2bfc8e686c0b6c2f5d7a6a6af7827365a71e616a92af6c0c369bac68edc` | First-round request (scope, authority table) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Claude_Review.md` | `91d5f411f80cdfbaf9ee0e14444572fc53d4ecf8eaea49439dde31366696bc7a` | First-round independent review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Astra_Review.md` | `2dac37b4860ff84816d27b33aa297eca2a640ae21210782e19cf4aa2459022a4` | First-round Astra review |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Repairs.md` | `42a4454310b7a106238133fea034653433a7df4a8093c28e30b2375b3707429e` | Second-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Repairs_Claude_Review.md` | `6dbb7ca5dd312e4d900727527136ce9570dccd77789357e1a841f9c8d7d7678d` | Second-round independent review (of Sol's round-one repairs) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Repairs_Astra_Review.md` | `8dcda78a508c6c661ffe148b9e19d99e95c357a5702867f21a4977ace3411ad7` | Second-round Astra review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `.dev/runs/s10br1/brief.md` | `7503f58f3aa00bdd78a5e3c38bcd541f715f89ff7c8f9c42e29f188b046beffd` | Claude's round-one repair brief (untracked) |
| `.dev/runs/s10br1/report.md` | `c5902f42f69302807b6efec5127a99763a75941718fb2b09feb0b0666f26c4b9` | Sol's round-one repair report (untracked) |
| `.dev/wt10b3/src/upms/README.md` | `90473a0b3690357ce26bb047b2e8d0a7bdb3275c31a5bbbb134e8ad72813f911` | Subject (changed) |
| `.dev/wt10b3/src/upms/coordination.py` | `04113c7e5775799dd0aaa2f760db4ff414df8dd025abff100d70663ccc6eb203` | Subject (changed) |
| `.dev/wt10b3/src/upms/db/migrate.py` | `7fcd0507d35d2ad372571d339425596749392dfa007be92d4beb6f6625a3ff9c` | Subject (changed) |
| `.dev/wt10b3/src/upms/db/migrations/0022_label_outcomes.sql` | `7976e88ba74469dca882aa09b85a4ac7f8c170939b746ecc11689547f1faaf6e` | Subject (new) |
| `.dev/wt10b3/src/upms/index_jobs.py` | `9fb04992703c9d07898e6248f153dcadef7c09e01e0deb39d348b684cb410053` | Subject (changed) |
| `.dev/wt10b3/src/upms/label_index.py` | `570bf6d1dc9c85600ef44f3494b3235c3dd74eba83f0742f3e4dcc531a1242fa` | Subject (changed) |
| `.dev/wt10b3/src/upms/worker.py` | `4d737dcf2d77e4a25d611be548f43ea5275b223df59f1b44fb59c45ab84cdbe3` | Subject (changed) |
| `.dev/wt10b3/tests/README.md` | `90a9b9e66b03797753177acb455e650ca73fcecc6c00c7c02893d2b48b8f5935` | Subject (changed) |
| `.dev/wt10b3/tests/review_mutants.py` | `09ffdbb986d9c06f47f1e3d696edadbfd3af8e7435cfd6739e2072902db16ee4` | Subject (changed) |
| `.dev/wt10b3/tests/test_increment10b_db.py` | `c690f07631ffaea843fec4b38d3b97aae4e496c47908c0973bdb6153ce677e50` | Subject (changed) |
| `.dev/wt10b3/src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` | Context (unchanged in this round) |
| `.dev/wt10b3/src/upms/resources.py` | `64c075f4814f9bd064b256d768f54b093ffb045bb3a513d863b6571031cedae5` | Context (unchanged in this round) |
| `.dev/wt10b3/src/upms/keys.py` | `4fd7224591da9135522c1f20dd110148b7dbc95bbcf151c8cceee07d85db584f` | Context (unchanged in this round) |
| `.dev/wt10b3/src/upms/index.py` | `92e03972c57133fab43581c03ffcb13ea8d963199cf3260d61cb303a0a5a8f7e` | Context (unchanged in this round) |
| `.dev/wt10b3/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in this round) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **R01.**
   - Can any label, or any deterministic failure, still be retried without bound?
   - Can a terminal outcome hide a label that should be embedded once its cause is gone, for example after a label correction?
   - Is the model check before the manifest sound?
2. **A03.** Can foreground inference still run below the reserve?
3. **R04.** Is `criteria_unevaluated` truthful and content-free? Does it change the offer's stored identity or paging?
4. **R02.** Is a REBUILD always a full re-embed? Does the carry fallback avoid an infinite loop? Can REBUILD then exceed the cap and fall back correctly?
5. **R03.** Can a doomed MERGE still commit an attempt or wrap a key?
6. **The tests and mutants.** Do they test what they claim?
7. **Regression** in `coordination`, `label_index`, `index_jobs`, `worker` and the migrations.

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 10b Second Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each round-two finding from both reviews;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 10b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
