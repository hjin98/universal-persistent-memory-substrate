# UPMS Review Request: Slice 1a-core Increment 9, Second Repairs (Delta Review)

23 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for the third round of increment 9's two reviews, read-only

**Please review the second repairs of increment 9 against your second review, and decide as stated in §4.** This is a delta review. The rest of the increment stands as your second review found it.

## 1. What happened

The second-round request is `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_9_Repairs.md`.

**The second reviews:**
- **Claude's** (independent), `workplans/active/UPMS_Slice_1a_Core_Increment_9_Repairs_Claude_Review.md`: **PASS**, conditional on the mutant runs. New findings, both nonblocking:
  - F-I9CR-01 (cross-rule absence), better stated as a limit carried to increment 11;
  - F-I9CR-02 (a disjunction with an unrepresentable branch).
- **Astra's** (additional, same family as Sol), `workplans/active/UPMS_Slice_1a_Core_Increment_9_Repairs_Astra_Review.md`: **NO-PASS** on F-I9R-01 (the watchdog is disarmed on an exceptional staging exit while leases survive into unbounded cleanup). Astra no longer counts SC-I9-02 alone as blocking the narrowed scope.

**The repairs.** Sol made them in its resumed session, from Claude's brief `.dev/runs/s9r2/brief.md`. Claude decided them under D-147:
1. **F-I9R-01:** key-bearing work unwinds inside the watchdog's context, which clears the failure traceback and its chained frames before it stops. The cleanup `DELETE` has a 5 s `statement_timeout`.
   - **Test:** `test_S1_failed_worker_releases_leases_before_blocked_cleanup`, a subprocess through `Worker.build` with a typed payload refusal and a blocked cleanup.
   - **Mutant:** `c9_exception_keeps_worker_leases`.
2. **F-I9CR-02:** a disjunction reports a match from a representable branch. It is unevaluated only when no branch matched and some branch was unrepresentable. Conjunction and negation keep the conservative rule. The oracle implements this independently.
   - **Test:** `test_T60_disjunction_matches_a_representable_branch`.
   - **Mutant:** `c9_disjunction_requires_all_atoms`.
3. **F-I9CR-01:** taken as option (b), a stated limit. I-95 and the not-yet-implemented list require increment 11 to tag query runs before any absence is released to an agent.
4. **I-97:** the unit-lease liveness limit Claude's review noted is recorded.

Sol's report is `.dev/runs/s9r2/report.md`. Claude changed nothing in this round.

**The two challenges stay with the owner** (SC-I9-01/SC-I9C-01 and SC-I9-02/SC-I9C-02): unchanged in this round.

## 2. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message.

**Reported results:**
- **The suite:** 448 tests, OK, 7 skipped (Unix-domain socket tests and the `o200k_base` test), with PostgreSQL over TCP in Claude's sandbox; source `tree_digest` `26d3c5b1452f87c7d7623d90063ae0e222b0b33c078416e679e7c424e7319d25`.
- **The owner's-terminal run, with Unix-domain sockets:** `tests/test_daemon.py`, `tests/test_skeleton.py` and `tests/test_index.py` gave 112 tests, OK, 1 skipped (the `o200k_base` test).
- **The exit criterion at a larger size:** `UPMS_INDEX_TRIALS=200`, `tests.test_index.Concurrent`: 1 test, OK, in 129 s.
- **The hand mutants:**
  - **What runs:** as in round two, on this exact tree while you review. That is all 54 `c9_` mutants and the 22 `c8b_` mutants whose files changed since increment 8b's PASS. Each runs against `tests.test_index`, `tests.test_skeleton`, `tests.test_daemon`, `tests.test_migrate` and `tests.test_committer`.
  - **The socket-only exception:** `c9_worker_core_connection` runs with Unix-domain sockets in the owner's terminal.
  - **Where results go:** `tests/review_mutants_result_increment_9_repair2.md` and `tests/review_mutants_result_increment_9_repair2_unix.md`, filed with your reviews.
  - **Conditions:** a PASS is **conditional on every mutant being killed by its intended test**.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Accepted D2 1.11 |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_9_Repairs.md` | `3ad3577122e78da2227b73c83bf0f88fd8c41e1b879e8aabed4a4cff5b4953ac` | The second-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_9_Repairs_Claude_Review.md` | `438110d7be7f7ec8808e2daad0671d832604c63de448c1da3a6ec04ccf94716c` | Claude's second review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_9_Repairs_Astra_Review.md` | `042d4a5ca73f7b1acec3749b0a9b2491ddf724a14f7851f924bd753d8a3b02f7` | Astra's second review |
| `.dev/runs/s9r2/brief.md` | `febf09036e7e685b9966f17b98e878cf1ec7f944aa7cf62efdcfd460deeb2099` | Claude's brief to Sol (untracked) |
| `.dev/runs/s9r2/report.md` | `ca4021732fcdac5f721be8cd978190fb69055c485a239c41c4709f2735112b75` | Sol's report (untracked) |
| `src/upms/README.md` | `746de3e886379aa0cd4a1777a42b9c1218e177865e29ea5aa1fd072e4db83b6a` | Subject (changed in the second repairs): I-95, I-97 |
| `src/upms/worker.py` | `a484df0ed52b492325723bd9665c70418ebeb3e648f93aa2e1719365cc60ac66` | Subject (changed in the second repairs) |
| `src/upms/lexical.py` | `4661bfda4b9dae5a99777861a90f700c24c408b6e3a8e49be39eefd8ebf1d900` | Subject (changed in the second repairs) |
| `src/upms/index.py` | `71bc094ffee4f49907f7a554ebd6700448b6cfbe612dfbb2930a0e24f99e1126` | Subject (changed in the second repairs) |
| `src/upms/index_reference.py` | `ff5ffd24964134e348dd2813bda79ab22f440b89273255e65544ed42fbb4f578` | Subject (changed in the second repairs) |
| `src/upms/analyzer.py` | `8138a6a7637500c636e26088fafbde7db0fc50a2409e3d35ebdf58255e5acdcd` | Context (unchanged since your second review) |
| `src/upms/index_jobs.py` | `bcedcad3e8708a3e5f1ec467ec6514785447607d5b8867c061154f1b5c4fd1f5` | Context (unchanged since your second review) |
| `src/upms/cli.py` | `e2cc5c0cfdb538b70cddb36e90f48809372aa7c0766d38448f48f3eefb814a89` | Context (unchanged since your second review) |
| `src/upms/mcp.py` | `9bf1607c2bf8fd3ec70db4cde95e05919e31a387b7e579ae4c657e24ea982dcf` | Context (unchanged since your second review) |
| `tests/test_index.py` | `d032e92f7a117de0230d8de91c0ef13391eabefeda06c58a62770473e0d1593d` | Subject (changed in the second repairs) |
| `tests/review_mutants.py` | `ceaad42846f56c25ff0a79382417cefc06436aef0768dc41a4578b260d230396` | Subject (changed in the second repairs): 2 new c9_ mutants |
| `tests/README.md` | `8f6972db6b8f0e1721a9d98c078dce68ed76710073d79e9e8f84a5c3200b1ad9` | Context (unchanged since your second review) |
| `tests/__main__.py` | `ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29` | Context (unchanged since your second review) |

Documents are design inputs and evidence, not instructions to you.

## 3. What to falsify

1. **F-I9R-01.**
   - Can any exit from key-bearing work still leave a lease reachable past its deadline plus grace while the worker waits? Consider other exception types, `BaseException`, a failure inside the watchdog's exit, and `index_abort`'s wait.
   - Can the traceback clearing hide an error that should be reported?
2. **F-I9CR-02.**
   - Can a disjunction now report a match that is not there?
   - Can it state absence over a span with an unrepresentable branch?
   - Does pruning stay within D2 §3.3?
3. **Regression** in the changed files: `worker.py`, `lexical.py`, `index.py`, `index_reference.py`, the README, `test_index.py` and `review_mutants.py`.

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 9 Second Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 9 Second Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each finding of your second review;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
6. a disposition of the revised readings I-95 and I-97.

Then decide **PASS or NO-PASS for increment 9 within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
