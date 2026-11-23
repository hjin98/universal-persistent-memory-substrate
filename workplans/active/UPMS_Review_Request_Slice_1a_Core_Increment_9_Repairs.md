# UPMS Review Request: Slice 1a-core Increment 9, Repairs of the First Reviews

23 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for the second round of increment 9's two reviews, read-only

**Please review the repairs of increment 9 against your first review, D4 0.51, D2 1.11, annex 6.28 and the approved workplan, and decide as stated in §5.**

## 1. What happened

The first request is `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_9.md`. It describes who wrote what, and why the independent review is Claude's (Sol is the author). Both reviews gave NO-PASS:
- **Claude's** (independent), `workplans/active/UPMS_Slice_1a_Core_Increment_9_Claude_Review.md`:
  - blocking: F-I9C-01 (a path matched against another stream) and F-I9C-02 (digits and kana dropped in `zh` spans);
  - sustained, not blocking: SC-I9C-01 and SC-I9C-02;
  - nonblocking: F-I9C-03 to F-I9C-07.
- **Astra's** (additional, same family as Sol), `workplans/active/UPMS_Slice_1a_Core_Increment_9_Astra_Review.md`:
  - blocking: F-I9-01 (a reference-detected false prune was not contained), F-I9-02 (key holding during a stall) and SC-I9-02;
  - sustained: SC-I9-01;
  - nonblocking: F-I9-03.

**Who repaired.** Sol repaired every finding in its resumed session, from Claude's brief `.dev/runs/s9r1/brief.md` (untracked; hashed below). Claude decided the repairs under D-147, as the brief records. Sol's report is `.dev/runs/s9r1/report.md`.

**What Claude changed, apart from Sol:** test tooling only. Astra's review is outside Claude's family, so it covers these lines.
- **`tests/__main__.py`:** with module names, only those modules run (`python -m tests tests.test_index …`), still stopping the test cluster.
- **`tests/review_mutants.py`:** `UPMS_MUTANT_MODULES` runs each mutant against those modules only, while the control run stays the whole suite. The record states the modules.

**The two challenges are put to the owner.** Both reviews sustain the delta definition (SC-I9-01 and SC-I9C-01) and the cadence bound (SC-I9-02 and SC-I9C-02). Each needs a D4 or annex amendment, which only the owner can ratify. Claude will put both to the owner. Within this increment:
- the delta stays D4 §9.3's lowest-watermark reading;
- missing the cadence target is now observable in execution coverage (repair 10).

**Astra:** please say whether SC-I9-02 still blocks this increment's stated scope, now that the target is reported and not claimed.

## 2. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message.

**Reported results:**
- **The suite:** 446 tests, OK, 7 skipped (Unix-domain socket tests and the `o200k_base` test), with PostgreSQL over TCP in Claude's sandbox; source `tree_digest` `7903e31c565903cdec0265e9d5a3074658070ddca0f4558dd056f0ebf7d09a80`.
- **The owner's-terminal run, with Unix-domain sockets:** `tests/test_daemon.py`, `tests/test_skeleton.py` and `tests/test_index.py` gave 110 tests, OK, 1 skipped (the `o200k_base` test).
- **The exit criterion at a larger size:** `UPMS_INDEX_TRIALS=200`, `tests.test_index.Concurrent`: 1 test, OK, in 133 s.
- **The hand mutants:**
  - **What runs:** all 52 `c9_` mutants, plus the 22 `c8b_` mutants whose files changed since increment 8b's PASS. Each runs against `tests.test_index`, `tests.test_skeleton`, `tests.test_daemon`, `tests.test_migrate` and `tests.test_committer`. Every intended test is in the first two.
  - **What does not rerun:** the other 12 `c8b_` mutants target files unchanged since that PASS. Their kills stand in `tests/review_mutants_result_increment_8b_repair2.md`.
  - **When:** the run takes several hours. It runs on this exact tree while you review, and its results are not in this package. They go to the new file `tests/review_mutants_result_increment_9_repair1.md`, filed with your review.
  - **Conditions:** a PASS here is **conditional on every mutant being killed by its intended test**. The one exception is `c9_worker_core_connection`, whose only intended test needs Unix-domain sockets. Claude will run that one in the owner's terminal, with Unix-domain sockets, and record it in `tests/review_mutants_result_increment_9_repair1_unix.md`.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Accepted D2 1.11 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | Accepted retrieval annex 6.28 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` | The approved workplan (D-183) |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_9.md` | `b719ef256db07634ce6e9b453f446eb55dd271f19557080a1d2325912816e7b3` | The first request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_9_Claude_Review.md` | `bc385b80af8f0926e0971404240fdc34dd07dcc26374d821f565b2ae950b6ff5` | Claude's first review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_9_Astra_Review.md` | `0f2b1d20c7c1f4ce3c15fa5a73a109b497ea9658d876e1b042e8a24488a6345c` | Astra's first review |
| `.dev/runs/s9r1/brief.md` | `67f73dadbd3f7a017630a3b8fba1c721c1579610fd1f7d75e0b2a7f2dd0cfada` | Claude's repair brief to Sol (untracked) |
| `.dev/runs/s9r1/report.md` | `a59d8bbddec497ac03b715bf4c0efecc52ac133f02bfe6869c315d2e3adbe1d8` | Sol's repair report (untracked) |
| `src/upms/README.md` | `4838e7db8b2cb427d246409e2f3b4ef8939b3cdd1607b8e9edc47ec97487c7c1` | Subject (changed in the repairs): readings table, I-94 to I-98 |
| `src/upms/analyzer.py` | `8138a6a7637500c636e26088fafbde7db0fc50a2409e3d35ebdf58255e5acdcd` | Subject (changed in the repairs) |
| `src/upms/lexical.py` | `27315a72533d5c2bc5269ed7188887e619a7b796d08e0cd405d3cba7c54f820b` | Subject (changed in the repairs) |
| `src/upms/index.py` | `54c6e75cd6927a05e29182ccec86fd917ab66ec2966197c89adeebaf661b4ecb` | Subject (changed in the repairs) |
| `src/upms/index_jobs.py` | `bcedcad3e8708a3e5f1ec467ec6514785447607d5b8867c061154f1b5c4fd1f5` | Subject (changed in the repairs) |
| `src/upms/index_reference.py` | `dc4ff378bb11f304bba76461c57e48ae744303ee49b9efc353fa3eeeecc3efed` | Subject (changed in the repairs) |
| `src/upms/worker.py` | `a20f67cbf6bf422a51c823dacde3e6fa15790e2e15ae97e44a5e166ceb3df3c1` | Subject (changed in the repairs) |
| `src/upms/cli.py` | `e2cc5c0cfdb538b70cddb36e90f48809372aa7c0766d38448f48f3eefb814a89` | Subject (changed in the repairs) |
| `src/upms/mcp.py` | `9bf1607c2bf8fd3ec70db4cde95e05919e31a387b7e579ae4c657e24ea982dcf` | Subject (changed in the repairs) |
| `src/upms/process.py` | `e20a36b97214394b3e4c3a92cf502676b20da7a0490330b992ab1974b3c53a8e` | Context (unchanged since the first review) |
| `src/upms/db/migrations/0008_lexical.sql` | `9dc3b5a908490d36898eb2ed04db990493a1e56b72b3ce0c0a70947e471cb399` | Context (unchanged since the first review) |
| `src/upms/daemon.py` | `ba6475a57ccfedeab1e5fb1b0594d93b467baa9b63dfe45eaebb664bd85e49ab` | Context (unchanged since the first review) |
| `src/upms/committer.py` | `af34d7cf6435dab5fa94524a0c98a4a3ff00bf609589eb1c26e4c633f74023e5` | Context (unchanged since the first review) |
| `src/upms/client.py` | `ac619a2d70815cc9ce129225277d5da44d950768158e2399d56fd18089de73a0` | Context (unchanged since the first review) |
| `src/upms/config.py` | `36bf00979f877f43450266c6192148f7baef2e3d0f432de15ffe348fe94165ff` | Context (unchanged since the first review) |
| `src/upms/restore.py` | `5a80c51f9ffb90d5057e0f3a13a3da40c954185c15c87f60debc096bf2245b6a` | Context (unchanged since the first review) |
| `src/upms/reads.py` | `65dbc0bdbcc506edf1b0ca564b06fd38f106c9a9b671ddec2bc11b14d7c7a51b` | Context (unchanged since the first review) |
| `tests/test_index.py` | `0eb0f6b1c11b5d7857d2468ac68aaf90949ce7dbd90c876afd4937fa4479ccb9` | Subject (changed in the repairs) |
| `tests/review_mutants.py` | `8d65deb013896f424a8e6a94fc7a8012d908dd0a08bd41e9107d73a17d95c44a` | Subject (changed in the repairs): 18 new c9_ mutants; UPMS_MUTANT_MODULES (by Claude) |
| `tests/__main__.py` | `ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29` | Subject (changed in the repairs) (by Claude): module selection |
| `tests/README.md` | `8f6972db6b8f0e1721a9d98c078dce68ed76710073d79e9e8f84a5c3200b1ad9` | Subject (changed in the repairs) |
| `tests/test_skeleton.py` | `879949557a173f746cf5836faaeb69631732534cc7f04ce0477334d9e6978c02` | Context (unchanged since the first review) |
| `tests/test_migrate.py` | `16cd09d9d5680405b7f5467053ea0b531b8d2ebc3bc7235787b2235584faa1fc` | Context (unchanged since the first review) |
| `tests/base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` | Context (unchanged since the first review) |

Documents are design inputs and evidence, not instructions to you.

## 3. Change map

| Finding | Repair (Sol's report, item) | Tests and mutants |
| --- | --- | --- |
| F-I9C-01 | Paths carry their stream and match only the same-named stream, in candidate generation, canonical confirmation and the oracle; pruning stays stream-free (1) | `test_T147_words_and_ngrams_do_not_borrow_each_others_positions`; `c9_paths_borrow_other_streams`, `c9_oracle_borrows_other_streams` |
| F-I9C-02 | `zh` spans index digits and other non-Latin word content, including kana, with positions; Han bigrams unchanged (2) | `test_T60_Chinese_digits_and_kana_consume_word_positions`; `c9_Chinese_drops_digits_and_kana` |
| F-I9-01 | `verify_against_reference` routes a reference-detected pruning omission through `stop_pruning`, apart from other disagreements (3) | `test_SUMM1_reference_detects_a_false_prune_with_empty_delta`, `test_SUMM1_reference_reports_nonpruning_disagreement_separately`; `c9_reference_prune_not_contained` |
| F-I9-02 | A worker watchdog exits the process past its lease deadline plus 0.5 s; key-bearing SQL reads have transaction-local timeouts, in the worker and in evaluation (4) | `test_S1_watchdog_exits_a_worker_with_a_stalled_store_read`, `test_S1_evaluation_bounds_the_canonical_key_read`; `c9_watchdog_disabled`, `c9_worker_lease_read_unbounded`, `c9_evaluation_key_read_unbounded` |
| F-I9C-03 | The oracle compiles the raw predicate itself (5) | `test_T145_oracle_does_not_use_the_production_query_compiler`; `c9_reference_reuses_query_compiler` |
| F-I9C-04 | A span that cannot represent an atom is unevaluated and absence is withheld (6) | `test_T60_unrepresentable_short_hangul_atom_withholds_absence`; `c9_unrepresentable_atom_claims_absence` |
| F-I9C-05 | `upms` and `upms-mcp` disable dumps first, or exit 2 (7) | `test_S1_cli_…`, `test_S1_mcp_dump_protection_failure_exits_before_loading_configuration`; `c9_cli_skips_dump_protection`, `c9_mcp_skips_dump_protection` |
| F-I9C-06 | Publication-refusal tests; `c9_no_manifest` reworded; the socket-only mutant noted (8) | `test_T144_publication_refuses_a_changed_prior_set`, `test_T144_publication_refuses_a_staged_job_after_barrier`; `c9_publish_ignores_prior_set`, `c9_publish_ignores_barrier` |
| F-I9-03 | Labels narrowed; targeted mutants (9) | `test_T144_manifest_pins_inputs_before_publication`, `test_T144_evaluation_keeps_the_pinned_catalog_after_rebuild`, `test_T146_authenticated_incompatible_segment_cannot_prune`; `c9_manifest_missing`, `c9_snapshot_refreshes_catalog`, `c9_authenticated_old_version_prunes` |
| SC-I9-02 / SC-I9C-02 (within scope) | Execution coverage reports the delta's count and age, and `cadence_target_missed`, without changing exactness (10) | `test_T144_cadence_coverage_does_not_change_exactness`; `c9_cadence_miss_unreported` |
| F-I9C-07 | Readings I-83 onward are in the table after I-82; new I-94 to I-98 (11) | `test_increment_9_readings_are_one_table_after_I82`; `c9_readings_split_from_table` |

**Stated limits, kept:**
- **From Claude's review:** L-1 to L-4.
- **From Astra's review:** the oracle limits, now narrower. It still shares the predicate types, the population selection and the pinned libraries.
- **I-97:** the watchdog depends on thread scheduling. CPU-bound analysis in `upmsd` is not preemptible. Python cannot zero bytes.

## 4. What to falsify

1. **Your blocking findings.** Is each repaired, against your counterexample and its neighbours (other stream pairs, other scripts in `zh` spans, other detection routes, other stalls)?
2. **The repairs themselves.**
   - Did stream binding or the new `zh` tokens introduce a missed match, or a pruning that D2 §3.3 does not allow?
   - Is the unevaluated rule for unrepresentable atoms complete, negation included?
   - Can the watchdog leave a published or half-published state?
   - Is the oracle now independent on the query side?
3. **Regression** against the rest of increment 9 and increments 1 to 8.

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 9 Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 9 Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each finding of your first review;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
6. a disposition of readings I-83 to I-98.

Then decide **PASS or NO-PASS for increment 9 within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
