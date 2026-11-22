# UPMS Review Request: Third Repairs of Increment 7 and the P-8 Probe (Fourth Round)

21 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review the repairs of your third NO-PASS of increment 7 and of the P-8 probe, and decide as stated in §3.**

Your third review is `workplans/active/UPMS_Slice_1a_Core_Increment_7_Second_Repairs_Astra_Review.md`. It reviewed commit `875e176`, and every changed file's predecessor is there, for a diff. The scope is unchanged.

## What changed, by finding

- **F-I7S-01 (an inspection failure read as absence): reading I-68.**
  - `backup._staging_state(path)` replaces `os.path.lexists`. It returns `os.lstat(path)` while the path remains and `None` only on `FileNotFoundError`. Any other `OSError` refuses with `archive_failed{incomplete, staging_not_cleared}`.
  - `_clear_staging` uses it in two places:
    - for its own root's leftovers;
    - for each record's directory, before and after removal.
  - The symbolic-link check now reads the `lstat` result.
  - The writer's own `finally` keeps the record when the check fails, rather than raising over the run's outcome, and the next run clears it.
  - **New tests:**
    - your counterexample: an earlier run's staging under a root whose search permission is removed refuses the next run, keeps the record and the deferral, and is cleared once access returns;
    - a writer whose final check fails after publication keeps its record, and the next run clears it.
  - **New mutants:**
    - `c7_inspection_failure_is_absence`;
    - `c7_final_check_failure_is_absence`.
  - `c7_staging_root_only` keeps its edit (the record loop no longer removes a directory) on the revised loop's new text; its old anchor no longer matched.
  - I-68 now says the following:
    - a refusal may need the owner to restore access, and the record is never erased to regain availability;
    - the recorded path is not a content identity, so copies made by hand elsewhere are outside the writer's custody.
- **F-I7S-02 (the saved result lacked its limits):** every result now carries `limits`, a fixed object with eight entries:
  - the rclone `local` stand-in for Google Drive;
  - provider-held copies listed but unsearched, with `none_missing_from_the_search` excluding them, so it is not an unqualified completeness verdict;
  - exact-substring search, not a decoder;
  - no frozen snapshot;
  - file classes by pathname syntax only (F-I7S-03);
  - races argued from source;
  - ordinary staging only;
  - F-I7-02.

  The small-run test checks that the object is present.
- **F-I7S-03:** taken as the limit you stated, saved in `limits.file_classes`.

Your other dispositions are taken as given. Everything here was written by Claude (Anthropic family), which cannot accept its own work; you are outside that family. Under D-147 the author prefers scoping a claim to chasing narrow edge cases; if a counterexample is better stated as a limit than repaired, please say so.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run tests.

**The author reports**, for your reading, not rerunning:
- `UPMS_PG_TCP=1 UPMS_PG_BIN=.dev/env/bin PYTHONPATH=src:. .dev/env/bin/python -m tests` against PostgreSQL 16.15: **335 tests, OK**, of which 24 are in `tests/test_keys.py`;
- `.dev/env/bin/python -I probes/gate0/test_p8_kms.py`: **22 tests, OK**;
- `.dev/env/bin/python -I probes/gate0/test_p13_full.py`: **6 tests, OK**;
- the increment's hand mutants (`UPMS_MUTANT_PREFIX=c7_ … tests/review_mutants.py`): **24 of 24 killed by their intended tests (control run 335 tests passed)**, recorded in the new file `tests/review_mutants_result_increment_7c.md`. The earlier result files are unchanged.
- smoke: **not rerun this round, since the search is unchanged and only the saved `limits` object was added. The previous round's smoke run of 200 + 20 units passed: 860 expected holders, each listed once; 220 aborted forms found; 1 expired cache copy found; 0 unlisted; 0 missing; 420 listed but inaccessible; PostgreSQL files classed heap 1393, wal 2, other 86**.

The cluster listened on 127.0.0.1, because the author's sandbox forbids Unix sockets. The tests run as an ordinary user, so the permission test's `chmod 0` takes effect.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `63ca3044d46227f28511484a49fe9b969d57791cac31832e9218f941f8ebcc22` | Repository rules, authority |
| `workplans/active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` | Ratification: D4 0.51, evidence 1.53, profile 0.60 accepted-current |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§15, §5.2 govern) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted profile 0.60 (§6, P-8) |
| `workplans/active/UPMS_Owner_Decision_P13_Counts_For_Gate0_2026-11-21.md` | `3bbcd25aeb5cf2fce3b432e736c98119da6ec2674cd9476dd9e065ff12fe8f48` | Owner decision D-174 (P-13 evidence) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_7_And_P8_Probe_Astra_Review.md` | `d036bc0002355f220c28c5779f318be0a974e18af45318c236a89ba02c017283` | Your first review (NO-PASS) |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_7_And_P8_Probe.md` | `e83fa5f090255e864b1dcef22a6a9d0bb9910fe6949efc13c8c7ccec15226a60` | The first round's request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_7_Repairs_Astra_Review.md` | `548cc778e95a84342c4c166cb860a980b991801a78220ee8916c4aba2d982a8d` | Your second review (NO-PASS) |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_7_Repairs_And_P8_Probe.md` | `58021ad504b23f2aa80ee4e7aece26489611c7d7e2e8706ad10f1d29fd5d98a9` | The second round's request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_7_Second_Repairs_Astra_Review.md` | `3e391454771714343d531ba60a305aa4a585460472106bcd2a41b3eed7ea7ecb` | Your third review (NO-PASS) |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_7_Second_Repairs_And_P8_Probe.md` | `3ee7e3eda13c6d8a32698b273766b574d95dc955e965559be3448d258d4d5925` | The third round's request |
| `src/upms/README.md` | `e6d64b3259a0255c1d97beb0789dbdb74bfc16040d299da2b3a2ff5ea380348d` | Implementation record: increment 7, both rounds of repairs, readings I-61 to I-68, F-I7-01, F-I7-02 |
| `src/upms/keys.py` | `c16cb4f7ab6d66bb42185d1b8ca0e9c75ca53c0347f5bdc31010f8dd1798369a` | Context (unchanged this round) |
| `src/upms/db/migrations/0005_scope_keys.sql` | `0e26b7f9a2acafbab326e0ed9ed3685a8aa4699a5416690282a8a7e37d753407` | Context (unchanged this round) |
| `src/upms/db/migrate.py` | `55e52983c78ffc38f1f70e922b69f4a690d3ccf59f7be47194deab86b9b278fa` | Context (unchanged this round) |
| `src/upms/crypto.py` | `51480226322350e2643584758860b83b5b4d391ba2bb5fb0b67149a471b1883a` | Context (unchanged this round) |
| `src/upms/capture.py` | `9cce27790bc0fae4bef5832bfec3ce19ff8f50206055de052c34054dbd2c3a98` | Context (unchanged) |
| `src/upms/bootstrap.py` | `c935e0ae879f7b57042f0430691212f54afec69fe05fddc20b539e3bf260ada9` | Context (unchanged) |
| `src/upms/restore.py` | `835d0c371fb3fa4b7f60905d23202a5e5a11f1b42137670ff43a70d68acdb845` | Context (unchanged) |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` | Context (unchanged) |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` | Context (unchanged): the pin, the key part, the test restore |
| `src/upms/backup.py` | `37020f7814ac4a04cb8f7df07f38da2a372bac348a688eb1744aa24c8a53f294` | Subject (repaired: confirmed absence, `_staging_state`; F-I7S-01) |
| `src/upms/release.py` | `79c34a1fd136522b3caf0843ada23b9b3c43453f4083696203d14cb7bc8ef15b` | Context (unchanged): barriers |
| `tests/test_keys.py` | `f0c5fddca997795749dc50ff10deff5e2bc9a95d8726d42f17348d5d3a7a8aa0` | Subject (2 new tests) |
| `tests/test_migrate.py` | `0080413b05e281e750527151393b6153bef0726a93ee445913b400011130633a` | Context (unchanged this round) |
| `tests/README.md` | `3374da86274bb6beb4308a63bd41e906d979b92717b799ef03206e43d699e866` | Subject (changed: mapping) |
| `tests/review_mutants.py` | `bb815a08c4237bf75e6efb27b753fbee82e09fb79e3a296e018badd051dc27cd` | Subject (2 new `c7_` mutants; `c7_staging_root_only` re-anchored on the revised loop) |
| `tests/review_mutants_result_increment_7a.md` | `f4dede2c64a3ac648306d80e87be4a6038469fbd95f6e9b825bb565564a6eca5` | Context: the second round's mutant run (unchanged) |
| `tests/review_mutants_result_increment_7b.md` | `6f0fe6ae56c57777d47f5fccc439eda026fbc37b20b5d32d8ae2ef99ce1e28d7` | Context: the third round's mutant run (unchanged) |
| `tests/review_mutants_result_increment_7c.md` | `6742816627bb35d06ba1785112fd1bfff5cd3149d4931c491656cb67458a3085` | Subject (new): this round's mutant run |
| `probes/gate0/p8_kms.py` | `3847a04693857bfd734bfa07515b5f256b55dc1feda9777081475a086d558c4a` | Subject (repaired: `LIMITS` saved with every result; F-I7S-02, F-I7S-03) |
| `probes/gate0/test_p8_kms.py` | `98c4428a37477376cc4b1a919d4c36a0f5f7577c813ff4b7770ee2b388b08cba` | Subject (the small run checks the limits) |
| `probes/gate0/p13_stage1_round_trip.py` | `39f72b3c6d940c49a2081a7c1173a9b1143497cfc212b0eecd59e2e66fc06348` | Context (unchanged): helpers the probe imports |
| `probes/gate0/README.md` | `14b40ce0684df69bf03dc2538ac29f981e9e84303e6841f8bb15a4e6c205cffd` | Subject (changed: the P-8 row) |

Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **F-I7S-01 and F-I7S-02.** Is each repaired, or honestly limited? In particular:
   - can any path still delete a staging record without confirmed absence of its directory;
   - does the writer's kept record ever hide or replace the run's own outcome;
   - does the saved result now carry every limit a reader needs?
2. **The revised I-68.**
3. **The P-8 probe.** Is it now fit to be run once as a library-level P-8 run?
4. **Regression** against increments 1 to 6a and the earlier rounds' repairs.

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 7 Third Repairs and P-8 Probe Review (Astra, Fourth Round)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition for each of F-I7S-01 to F-I7S-03;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
6. a disposition of I-68 as revised.

Then decide **PASS or NO-PASS for increment 7 within its stated scope**, and separately **whether the P-8 probe is fit for one run**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Slice_1a_Core_Increment_7_Third_Repairs_Astra_Review.md`.
