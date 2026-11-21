# UPMS Review Request: Repairs of Increment 7 and the P-8 Probe (Second Round)

21 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review the repairs of your NO-PASS of increment 7 and of the P-8 probe, and decide as stated in §3.**

Your first review is `workplans/active/UPMS_Slice_1a_Core_Increment_7_And_P8_Probe_Astra_Review.md`. The reviewed state is commit `57cfe6e`, and every changed file's predecessor is there, for a diff. The scope is as before: scope-key rotation and destruction at library level (D4 0.51 §15, §5.2, R11), and the P-8 probe as profile 0.60 §6's run. Data, index, segment and hub key destruction, deletion barriers, a rotation command and `upmsd`'s start-up remain outside it.

## What changed, by finding

- **F-I7P-01 (aborted rotation): readings I-67 and I-62.**
  - A rotation now records its candidate `pending` in a fenced transaction under the reference the KMS will create. Only then does the KMS create it (`LocalKeyStore.create_scope_key(ref)`).
  - Activation does every wrap before any row is rewritten, and requires the candidate still `pending`.
  - On any failure, `_abandon` marks it `abandoned` in a fenced transaction, only if still `pending`, and then removes it from the KMS. An activation that did commit is never abandoned, because the outcome is read from canonical state under the fence.
  - If the abandonment cannot run, the candidate stays `pending`. The scope's next rotation is then refused, destruction defers it, and `complete_destructions` abandons and removes it.
  - `inventory_copies` lists each pending or abandoned candidate as a `candidate` copy, with `recoverable`.
  - New tests:
    - a rotation stopped after rewriting a row;
    - a candidate left `pending` because the abandonment itself failed.

  The outage test now also stops after rewritten rows. Migration 5 gains the `pending` and `abandoned` states and one pending candidate per scope. It is not deployed anywhere, so it is revised in place rather than by a migration 6.
- **F-I7P-02 (build-to-publication gap): reading I-68.**
  - `upms_meta.archive_staging` records each archive from before its build until its staging directory is gone, with its cut once known.
  - The next writer run removes a crashed run's staging, then its rows.
  - Destruction defers `archive_staging`, and the inventory lists `staging` copies.
  - New tests:
    - a destruction attempted between build and publication defers `archive_staging` alone;
    - a crashed writer's leftover record defers until the next run clears it.
- **F-I7P-03 (expired cache copies):** `KeyCache.held` reports every copy the cache holds, expired or not, until removed, and the listing marks `expired`. New test: an expired copy is listed until `purge_expired`.
- **F-I7P-04 (comparison):** `compare` is rewritten.
  - **The record:** the probe records every wrap the KMS performs. It observes each unit's committed form after every step that can change it, so its forms come from its own record, not from the inventory.
  - **The comparison runs both ways:**
    - each committed form is listed exactly once;
    - each listed form was wrapped;
    - an aborted form may lie only in PostgreSQL's relation files or log, and only under a listed candidate.
  - **Every hit is assessed.** That covers each form's bytes, its header, and its body after the format byte. A write-ahead-log update record can omit the bytes a new row shares with the old one, and those can end with the format byte.
  - **PostgreSQL's files are classed:** `heap`, `wal`, and each other directory.
  - **Inside a listed archive:** it must hold exactly the form of its listed wrapper.
  - **Every form a wrapper can still unwrap must be found.**
  - **A checkpoint** precedes the search.
  - **The cache** is read directly, not through `held`.
  - **New tests:** your four counterexamples, among them a missing historical form, an invented entry, header hits and an extra archive form; and probe runs in which:
    - candidates are not listed;
    - the inventory omits an expired cache copy;
    - a remote holder is ignored.
- **F-I7P-05 (targets):** the probe now archives to both classes profile §3.5 binds:
  - a `local` target;
  - a `remote` target through rclone. As in `tests/test_backup.py`'s `Remote` class, it uses rclone's `local` backend, in a configuration the probe writes in its work directory.

  A replaced remote copy becomes `provider_held`. The probe checks that it alone keeps the old version from destruction. It reports `provider_held` copies as listed but inaccessible to the search, never as found. Google Drive itself is not exercised and no credential is read. Whether this library-level, stand-in run counts for Gate 0 is the owner's decision, which the author will ask for. D-174 does not transfer.
- **F-I7P-06:** I-63 and the docstring say a deferral changes no key, no key-version state and no copy, while its fenced transaction still advances the tenant's position.

**New finding, F-I7-02** (medium, pre-existing, routed to D4 §14.5, §15 and the owner):
- No exit from `provider_held` is implemented, so a version cut into a remote archive is never destroyed.
- Under profile 0.60 every archive goes to Google Drive. After the first archive, only a version created and retired between two cuts can be destroyed.
- The probe's destruction step therefore destroys such a version, and step 6 records the permanent deferral.

**Your dispositions of I-61, I-64, I-66 and F-I7-01** are taken as given. I-61 now also carries the two new states, which I-67 explains.

Everything here was written by Claude (Anthropic family), which cannot accept its own work; you are outside that family. Under D-147 the author prefers scoping a claim to chasing narrow edge cases; if a counterexample is better stated as a limit than repaired, please say so.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run tests.

**The author reports**, for your reading, not rerunning:
- `UPMS_PG_TCP=1 UPMS_PG_BIN=.dev/env/bin PYTHONPATH=src:. .dev/env/bin/python -m tests` against PostgreSQL 16.15: **332 tests, OK**, of which 21 are in `tests/test_keys.py`;
- `.dev/env/bin/python -I probes/gate0/test_p8_kms.py`: **17 tests, OK**;
- `.dev/env/bin/python -I probes/gate0/test_p13_full.py`: **6 tests, OK**;
- the increment's hand mutants (`UPMS_MUTANT_PREFIX=c7_ … tests/review_mutants.py`): **21 of 21 killed by their intended tests (control run 332 tests passed)**, recorded in the new file `tests/review_mutants_result_increment_7a.md`. The first round's result file is unchanged.
- smoke runs of the revised probe: **three runs at 8 + 3 units and one at 200 + 20 units (147 s): every check held, every unit's aborted form found under its listed candidate, no copy unlisted or missing, provider-held copies reported inaccessible**. They are not the run of record.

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
| `src/upms/README.md` | `83cfed227b43a728cba18627d7aaf6a898b2426d92740f377653b8a545b0c41d` | Implementation record: increment 7 and its repairs, readings I-61 to I-68, F-I7-01, F-I7-02 |
| `src/upms/keys.py` | `c16cb4f7ab6d66bb42185d1b8ca0e9c75ca53c0347f5bdc31010f8dd1798369a` | Subject (repaired: candidates, staging, inventory) |
| `src/upms/db/migrations/0005_scope_keys.sql` | `4a7354326ca0bf1a7a3650e29bfb6a8715e7c273d5768fc4afe14f363f02a848` | Subject (revised: candidate states, `archive_staging`) |
| `src/upms/db/migrate.py` | `55e52983c78ffc38f1f70e922b69f4a690d3ccf59f7be47194deab86b9b278fa` | Subject (changed: version 5) |
| `src/upms/crypto.py` | `51480226322350e2643584758860b83b5b4d391ba2bb5fb0b67149a471b1883a` | Subject (repaired: named creation, `held` reports expired copies) |
| `src/upms/capture.py` | `9cce27790bc0fae4bef5832bfec3ce19ff8f50206055de052c34054dbd2c3a98` | Subject (changed: wrap again under the current version) |
| `src/upms/bootstrap.py` | `c935e0ae879f7b57042f0430691212f54afec69fe05fddc20b539e3bf260ada9` | Subject (changed: version 1) |
| `src/upms/restore.py` | `835d0c371fb3fa4b7f60905d23202a5e5a11f1b42137670ff43a70d68acdb845` | Subject (changed: backfill for an earlier schema) |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` | Context (unchanged) |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` | Context (unchanged): the pin, the key part, the test restore |
| `src/upms/backup.py` | `df6f6468413ab9c7448fe80083243425d9a3cc89bcc22df7c9f40c3124d81f54` | Subject (changed: the staging record) |
| `src/upms/release.py` | `79c34a1fd136522b3caf0843ada23b9b3c43453f4083696203d14cb7bc8ef15b` | Context (unchanged): barriers |
| `tests/test_keys.py` | `29200cb6088788d6ed3335b545c1b3cd92efdb4d118fa7a301b0c3a314d9c546` | Subject (5 new tests) |
| `tests/test_migrate.py` | `0080413b05e281e750527151393b6153bef0726a93ee445913b400011130633a` | Subject (changed: the table set) |
| `tests/README.md` | `1c54baca6f18d094d024ecbe514e14e2e5da14f7bf21a8c479b14959bd51272a` | Subject (changed: mapping) |
| `tests/review_mutants.py` | `34bf60a248093b941c0980e2ced99b531deaa89ab9d3b5934224d476dfdf59c9` | Subject (7 new `c7_` mutants, 2 anchors moved) |
| `tests/review_mutants_result_increment_7a.md` | `f4dede2c64a3ac648306d80e87be4a6038469fbd95f6e9b825bb565564a6eca5` | Subject (new): this round's mutant run |
| `probes/gate0/p8_kms.py` | `7f64054a0ddf29725fd883fa0cf54ca96127bf412aa3454cfecf0e1f634c3c32` | Subject (revised): the P-8 probe |
| `probes/gate0/test_p8_kms.py` | `8b97b4d0766334a4c13abbed97937f526a8a4d5576e4304644b3f56873db5cf8` | Subject (revised): its tests |
| `probes/gate0/p13_stage1_round_trip.py` | `39f72b3c6d940c49a2081a7c1173a9b1143497cfc212b0eecd59e2e66fc06348` | Context (unchanged): helpers the probe imports |
| `probes/gate0/README.md` | `4b4d65faadcde3c72d20311bdc1c6224f851c4542babadc7aef44460b5bd47a7` | Subject (changed: the P-8 row) |

Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **Your findings F-I7P-01 to F-I7P-06.** Is each repaired, or honestly limited? In particular:
   - can a candidate's wrapped forms remain unwrappable and unlisted;
   - can `_abandon` or `complete_destructions` abandon a candidate whose activation committed, or race one that is committing;
   - can an archive in staging or being published hold a version that destruction does not see, including across a crashed writer;
   - can the inventory omit a cached copy.
2. **The new readings I-67 and I-68**, and the revised I-62, I-63 and I-65: do they concretize D4 0.51 or change it? Is revising migration 5 in place acceptable for an undeployed schema?
3. **The P-8 probe.**
   - Does `compare` now realize profile 0.60 §6's pass condition in both directions, with no false pass you can construct?
   - Are its classes of PostgreSQL files, its checkpoint and its body needle sound?
   - Is reporting `provider_held` copies as listed but inaccessible honest?
   - Is the probe fit to be run once as a library-level P-8 run, its stand-in remote stated?
4. **F-I7-02**: is it stated correctly, and is its severity right?
5. **Regression** against increments 1 to 6a, including the writer's staging record in `backup.py`. Also: does this bear on D-174?

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 7 Repairs and P-8 Probe Review (Astra, Second Round)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition for each of F-I7P-01 to F-I7P-06;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
6. dispositions of I-62, I-63, I-65, I-67, I-68 and F-I7-02.

Then decide **PASS or NO-PASS for increment 7 within its stated scope**, and separately **whether the P-8 probe is fit for one run**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Slice_1a_Core_Increment_7_Repairs_Astra_Review.md`.
