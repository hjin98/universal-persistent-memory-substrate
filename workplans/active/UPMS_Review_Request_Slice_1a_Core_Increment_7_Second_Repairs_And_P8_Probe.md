# UPMS Review Request: Second Repairs of Increment 7 and the P-8 Probe (Third Round)

21 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review the repairs of your second NO-PASS of increment 7 and of the P-8 probe, and decide as stated in §3.**

Your second review is `workplans/active/UPMS_Slice_1a_Core_Increment_7_Repairs_Astra_Review.md`. It reviewed commit `18e4f85`, and every changed file's predecessor is there, for a diff. The scope is unchanged: scope-key rotation and destruction at library level (D4 0.51 §15, §5.2, R11), and the P-8 probe as profile 0.60 §6's run.

## What changed, by finding

- **F-I7R-01 (a staging record forgotten under another staging root): reading I-68.**
  - Each `upms_meta.archive_staging` row now names its own directory, `staging_dir`: the real path of the writer's staging root joined with the archive's identifier, recorded with the row before the build.
  - `Writer._clear_staging` first removes the leftovers under its own root, as before. It then takes each of the tenant's rows and removes the directory that row names. It deletes the row only once that directory is gone.
  - A row whose directory lies outside the instance's data directory, is a symbolic link, or is not named by its archive is never removed from there. The run refuses with `archive_failed{incomplete, staging_not_cleared}`, and the row keeps holding its versions.
  - The writer's own `finally` checks the same recorded path.
  - Migration 5 gains the column. It is still undeployed, and you accepted revising it in place on that premise.
  - **Tests:**
    - the crash test now leaves a real staging directory with a file, beside its record, and checks the next run removes both;
    - a new test is your counterexample: a successor writer under another admitted staging root removes the earlier directory before its record, and only then can the version be destroyed.
  - **Mutant:** `c7_staging_root_only` deletes each record without touching its directory.
- **F-I7R-02 (provider-held copies omitted from the inventory went unseen):**
  - The probe records every archive it writes, with its target, its name and the units captured before it.
  - A unit's expected holders come from that record:
    - every local archive written after the unit's capture whose file the probe still sees;
    - every remote archive written after it, since the provider may keep a replaced copy the stand-in no longer shows.
  - `compare` takes that set. It requires each expected holder listed exactly once, and every listed archive to be expected, before any is classed accessible or inaccessible.
  - The result reports `expected_archive_holders`.
  - **Tests:**
    - a probe run with your filter (inventory without `provider_held` archives) fails;
    - `compare` reports an expected holder left out, or listed twice, as unlisted;
    - it reports a listed archive the probe did not write as missing.
- **F-I7R-03 (directory names explained stray files):** `pg_class` now classes PostgreSQL's files by validated name:
  - `heap`: `base/<digits>/<digits>`, with an optional `_fsm`, `_vm` or `_init` fork and `.N` segment;
  - `wal`: `pg_wal/` and 24 upper-case hexadecimal digits;
  - every other file: `other:<its relative path>`, which explains no copy.

  Tests: a probe run with your `PGDATA/base/stray.bin` fails with one unlisted copy, and a table of names covers stray names in `base`, `base/<db>`, `pg_wal` and `pg_wal/archive_status`.
- **F-I7R-04:** the README's account of the abort and outage tests now describes the two stimuli separately.
- **Editorial:**
  - I-61's state list now names all five states;
  - F-I7-02 is restated as you put it: versions represented in surviving or provider-held remote archives stay deferred, and the exits D4 §14.5 already names are cited with profile §3.5's binding;
  - the probe's docstring and README row describe the new oracle.

**Your dispositions of F-I7P-01, F-I7P-03, F-I7P-05, F-I7P-06, I-62, I-63, I-65, I-67 and F-I7-02** are taken as given except where a repair above touches them.

**Not repaired, stated as limits:**
- The search is an exact-substring search, not a WAL decoder.
- The checkpoint is not a frozen physical snapshot.
- Provider-held copies stay listed but inaccessible, never found.
- Concurrency between activation and cleanup is argued from source, not executed.

The probe's result keeps those limits beside its checks.

Everything here was written by Claude (Anthropic family), which cannot accept its own work; you are outside that family. Under D-147 the author prefers scoping a claim to chasing narrow edge cases; if a counterexample is better stated as a limit than repaired, please say so.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run tests.

**The author reports**, for your reading, not rerunning:
- `UPMS_PG_TCP=1 UPMS_PG_BIN=.dev/env/bin PYTHONPATH=src:. .dev/env/bin/python -m tests` against PostgreSQL 16.15: **333 tests, OK**, of which 22 are in `tests/test_keys.py`;
- `.dev/env/bin/python -I probes/gate0/test_p8_kms.py`: **22 tests, OK**;
- `.dev/env/bin/python -I probes/gate0/test_p13_full.py`: **6 tests, OK**;
- the increment's hand mutants (`UPMS_MUTANT_PREFIX=c7_ … tests/review_mutants.py`): **22 of 22 killed by their intended tests (control run 333 tests passed)**, recorded in the new file `tests/review_mutants_result_increment_7b.md`. The earlier result files are unchanged.
- a smoke run of the repaired probe: **one run at 200 + 20 units: every check held; 860 expected archive holders (200 units × 4, 20 × 3), each listed once; 220 aborted forms found under their listed candidates; 0 unlisted, 0 missing; 420 listed but inaccessible (provider-held); PostgreSQL files classed 1393 heap, 2 wal, 86 other**. It is not the run of record.

The cluster listened on 127.0.0.1, because the author's sandbox forbids Unix sockets.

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
| `src/upms/README.md` | `694f8da7d7bcdbad9e512b638d7c0187bd34ab9800eae83cf2fb4c3360760f56` | Implementation record: increment 7, both rounds of repairs, readings I-61 to I-68, F-I7-01, F-I7-02 |
| `src/upms/keys.py` | `c16cb4f7ab6d66bb42185d1b8ca0e9c75ca53c0347f5bdc31010f8dd1798369a` | Context (unchanged this round) |
| `src/upms/db/migrations/0005_scope_keys.sql` | `0e26b7f9a2acafbab326e0ed9ed3685a8aa4699a5416690282a8a7e37d753407` | Subject (revised again: `archive_staging.staging_dir`) |
| `src/upms/db/migrate.py` | `55e52983c78ffc38f1f70e922b69f4a690d3ccf59f7be47194deab86b9b278fa` | Context (unchanged this round) |
| `src/upms/crypto.py` | `51480226322350e2643584758860b83b5b4d391ba2bb5fb0b67149a471b1883a` | Context (unchanged this round) |
| `src/upms/capture.py` | `9cce27790bc0fae4bef5832bfec3ce19ff8f50206055de052c34054dbd2c3a98` | Context (unchanged) |
| `src/upms/bootstrap.py` | `c935e0ae879f7b57042f0430691212f54afec69fe05fddc20b539e3bf260ada9` | Context (unchanged) |
| `src/upms/restore.py` | `835d0c371fb3fa4b7f60905d23202a5e5a11f1b42137670ff43a70d68acdb845` | Context (unchanged) |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` | Context (unchanged) |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` | Context (unchanged): the pin, the key part, the test restore |
| `src/upms/backup.py` | `d72c9942c9b59b40f7d515816a335f5f8fc52779624576bd3c0648b39da9746e` | Subject (repaired: each staging record names its directory; F-I7R-01) |
| `src/upms/release.py` | `79c34a1fd136522b3caf0843ada23b9b3c43453f4083696203d14cb7bc8ef15b` | Context (unchanged): barriers |
| `tests/test_keys.py` | `9c2c9b01a03c29ab5216ec1792e5241981cef24e263f3bb7c0a56d26180298f9` | Subject (1 new test; the crash test now leaves a directory) |
| `tests/test_migrate.py` | `0080413b05e281e750527151393b6153bef0726a93ee445913b400011130633a` | Context (unchanged this round) |
| `tests/README.md` | `d70d7868fe5a1cf752cb23e910bfeaa3f8bfed0ee8b5effdf00493b562d8bed0` | Subject (changed: mapping) |
| `tests/review_mutants.py` | `1ce73fb2a837f7abe947cee5e38d8b88fb44a361ae4d0c0ad47326a7b58ea088` | Subject (1 new `c7_` mutant, 2 anchors moved) |
| `tests/review_mutants_result_increment_7a.md` | `f4dede2c64a3ac648306d80e87be4a6038469fbd95f6e9b825bb565564a6eca5` | Context: the second round's mutant run (unchanged) |
| `tests/review_mutants_result_increment_7b.md` | `6f0fe6ae56c57777d47f5fccc439eda026fbc37b20b5d32d8ae2ef99ce1e28d7` | Subject (new): this round's mutant run |
| `probes/gate0/p8_kms.py` | `2fe6ab26174f8b9f0aa2f642bf89b4a188dbb1401c5f820385918c2214560c9e` | Subject (repaired: expected holders, file classes; F-I7R-02, F-I7R-03) |
| `probes/gate0/test_p8_kms.py` | `5784ae2ddcf73e71d1217f9dbd7b0b61426bac8994ecea5bcfb6676c32cf01ee` | Subject (5 new tests) |
| `probes/gate0/p13_stage1_round_trip.py` | `39f72b3c6d940c49a2081a7c1173a9b1143497cfc212b0eecd59e2e66fc06348` | Context (unchanged): helpers the probe imports |
| `probes/gate0/README.md` | `aa8bcd89e92fe5915086d0af76321770a6eeb994f4fef253992cabf63bb1434a` | Subject (changed: the P-8 row) |

Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **F-I7R-01 to F-I7R-04.** Is each repaired, or honestly limited? In particular:
   - can a staging record be deleted while the directory it names, or any other copy of that staging, survives;
   - can a refusal under `staging_not_cleared` leave the writer unable to run without an owner's action, and is that acceptable;
   - can the probe still pass with a possible holder missing from the inventory, or with a hit in a PostgreSQL file that is not a relation file or a log segment.
2. **The revised I-68** and the migration change.
3. **The P-8 probe.** Is it now fit to be run once as a library-level P-8 run, its stand-in remote and the limits above stated?
4. **Regression** against increments 1 to 6a and the earlier rounds' repairs.

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 7 Second Repairs and P-8 Probe Review (Astra, Third Round)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition for each of F-I7R-01 to F-I7R-04;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
6. a disposition of I-68 as revised.

Then decide **PASS or NO-PASS for increment 7 within its stated scope**, and separately **whether the P-8 probe is fit for one run**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Slice_1a_Core_Increment_7_Second_Repairs_Astra_Review.md`.
