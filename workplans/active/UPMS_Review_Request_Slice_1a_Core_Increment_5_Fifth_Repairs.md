# UPMS Review Request: Fifth Repairs of Increment 5 (Optional Backup)

15 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review the repairs of your fifth review, `UPMS_Slice_1a_Core_Increment_5_Fourth_Repairs_Astra_Review.md` (NO-PASS: F-I5U-01 to F-I5U-05), and decide as stated in §3.** The repairs, with their readings in `src/upms/README.md`:
- **F-I5U-01:** the resolver now joins paths as rclone does: an empty root keeps the suffix as given, so `via:backups` over a bare `local` remote stays relative. A local directory reached by a **relative** path depends on the working directory of whichever rclone process runs, so it is **unresolved**, never guessed. That holds for a direct `local` remote and for an alias chain alike. An unresolved due target is refused `target_unavailable`; an unresolved holder refuses every due target. The same identity feeds the alias check and admission (I-33).
- **F-I5U-02:** `Writer.run` now holds an exclusive `flock` on a file in the data directory for the whole run, as well as the PostgreSQL advisory lock. The file lock ends only when the run returns or its process dies, so a successor waits until the first writer can no longer act. A lost advisory session is not an error at unlock. **Claim limit:** writers of one tenant that share this data directory, which is every writer of a single-host instance; a writer on another host is outside the guarantee (I-36).
- **F-I5U-03:** a copy counts as verified off-machine only if its remote resolves to a provider backend (`off_machine`). A remote that resolves to a local directory, or that is unresolved, does not count; with only such copies the row is `none`, everything. `protection` takes the rclone configuration; without it no remote copy is verified off-machine. **Claim limit:** a provider served from this machine itself (a localhost WebDAV or S3 server) cannot be told apart. The tests' use of an rclone `local` remote as off-machine storage is now explicit, test by test (`off_machine_stand_in`) (I-37).
- **F-I5U-04:** with no provider hash, verification hashes the copy as `rclone cat` streams it back, and checks its length; nothing is written locally. A stream that fails, differs, or stalls past the transfer timeout (it is then killed) leaves the copy unverified (I-31).
- **F-I5U-05:** checks were added before the configuration read, the key part's write and step 5. The module docstring and I-20 now list the exact boundaries, and state that a call already running is not interrupted (I-20).

Everything here was written by Claude (Anthropic family); you are outside that family. The scope is unchanged. Restore steps 2 to 5, containment, deletion-copy states, the triggers and the `upms-backup` process stay out of scope, except where this code forecloses them.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run tests or mutants.

The author reports:
- 257 tests pass against PostgreSQL 16.15 over 127.0.0.1, 96 of them in `tests/test_backup.py`.
- The committed mutant record covers 73 mutants: 72 killed by their intended tests, 1 killed incidentally, none surviving. `r5_11` (the payload-set check) is still killed only incidentally, by the consistent-omission test, as in the last three rounds.
- The two new checks after the key export (before the configuration read and before the key part's write) mask each other: removing either alone is caught by the other, before anything more is read or written. They therefore share one mutant, `v5_05_no_checks_after_key_export`, which removes both.
- With the file lock added, `r5_02_no_archive_lock` (which removed only the advisory lock) survived a first full run: on one host either lock alone serializes writers, so they mask each other. Its definition now removes both, and the committed record is from a full rerun with that definition. The advisory lock is kept but no claim rests on it alone (I-36).
- `test_u02_a_lost_lock_session_does_not_let_a_second_writer_in` ends the first writer's advisory-lock session with `pg_terminate_backend` while that writer is paused between its move and its `current` record. It then checks that a second writer reaches no build hook within 3 s, and that once both finish only the second writer's copy is current and on disk.
- Three earlier tests that need an off-machine copy now say so with `off_machine_stand_in`: `test_single_on_remote_keeps_the_replaced_copy_provider_held`, `test_old_off_machine_copy_warns`, `test_06_loss_is_measured_from_the_cut_and_only_surviving_copies_count`.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `e84076cd6d851f3dcda6ef0afb8bf1f156486f2f4458c0ec47619d12bf98bad2` | Repository rules, authority |
| `workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` | Ratification: core 6.29, D4 0.48 and evidence 1.50 accepted-current |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§12.7) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` | Accepted D4 0.48 (governs the code) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` | Accepted evidence 1.50 |
| `workplans/active/UPMS_Owner_Decision_Cloud_Target_2026-11-15.md` | `efe8a4e8b0efd3ccb8cf20f6189270c8636f14c7b97fc5d30c580cdcb8195789` | Owner decision D-166 (Google Drive) |
| `workplans/active/UPMS_Gate0_Probe_P14_Provider_2026-11-15.md` | `c1d5d770784bae5334b31f192f10b19dacb3e1d3a021db33d1f7064bf0ba83d8` | Probe P-14 (provider behaviour; direct uploads only) |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_55.md` | `12c63d0552414f9696de402f61573b26fc67fd25effc2b544f36c9032301d30f` | Profile 0.55 (proposal; §3.5 exclusive remote folder) |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_55_Change_History.md` | `0a2cf4b809d1b34f16d4ae7cfb8b98d0b9a98c951fa61f982601b6122655912e` | Change map 0.54 → 0.55 |
| `workplans/active/UPMS_Slice_1a_Core_Increment_5_Astra_Review.md` | `6f2857499775e93a81f0ee18b4a09e33abe5a9d218daf9308726aaee4d3e3345` | Your first review (F-I5B-01 to F-I5B-12) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_5_Repairs_Astra_Review.md` | `af72fd512e93c41c8b08a62bc3885b04112981ed42e78cd8318f9f07de56303f` | Your second review (SC-I5R-01, F-I5R-01 to F-I5R-10) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_5_Second_Repairs_Astra_Review.md` | `8d213de331e29a6bad144a8e71c17aae744bfb22fedcd224b901f6ed0e286697` | Your third review (SC-I5S-01, F-I5S-01 to F-I5S-06) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_5_Third_Repairs_Astra_Review.md` | `b5303856db11c1bf682b982b13689e106c25b5d642c44e19cdbbf4e7fc5d951b` | Your fourth review (F-I5T-01 to F-I5T-07) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_5_Fourth_Repairs_Astra_Review.md` | `fb7f1463ad58911513094fb7db4c6680cfd01adc885a2575585bc25ec34ac8f8` | Your fifth review, being repaired |
| `src/upms/README.md` | `d2b4d35080cfcdc39caac31bff6fb84d96bd9b14a4497da78192da22752e5f65` | Implementation record: readings I-16 to I-37, the five repair tables |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` | Subject (repaired) |
| `src/upms/backup.py` | `5bcb559ad2a25986ecc95d1990b5e7699ac2570be57147f3f1e5bacc040c5fad` | Subject (repaired) |
| `src/upms/db/migrations/0002_backup.sql` | `f5426eb3c656e8cf97fcb9a1f21311d1b58eff4edc14c5d46e6517b3844eb4d5` | Subject |
| `src/upms/recovery_log.py` | `af1f2b9ca62b1b788f7028bdcae83729de4fe632564ac57fb17a736170e4379e` | Subject |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` | Subject |
| `src/upms/errors.py` | `0631957ad95aa0b93c9d86adc5d9fa97382342fb223bd9bed982e322eda509c0` | Subject |
| `src/upms/db/migrate.py` | `201924eda76a72c9e70c741223a86827de0a184f44e0a88ac139111ec468232c` | Subject |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` | Context |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` | Context |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` | Context |
| `src/upms/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` | Context |
| `tests/test_backup.py` | `be965213d029284b7bb94dc3977cf13498dbe9013c5117f64caaa3c9828dda90` | Subject: 96 tests, 8 in class FifthRepairs |
| `tests/review_mutants.py` | `c18a82a0a8852401de9d5fd57b22793e76be99e7409aa48cb1894da0d74b9384` | Subject: mutants b5_, r5_, s5_, t5_, u5_ and v5_ (73) |
| `tests/review_mutants_result_increment_5.md` | `94615e9089df13279753e7e700316c4ff5f4dd42e57a47a55a4ea37f09a73b33` | The mutant run's record: 72 of 73 killed by their intended tests, 1 incidental |
| `tests/README.md` | `6141f5fe0f22d40e5cc59ea03d8ebd80f1fb8d052effdad2fb9b5929b42c15a4` | Tests: mapping to evidence cases |
| `tests/test_migrate.py` | `403d65f668499b487c57433264b274461d35082512d6ed759d51c28dee8f2e65` | Subject |
| `pyproject.toml` | `dd1c57d770673ca18c01824feb2372581329c5df21cd761c09c8d52717266fa6` | Subject |
| `probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` | Subject |

Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **Each repair.** Is your counterexample removed without a new one? Check in particular:
   - alias compositions: to a bare `local:` remote, with relative and absolute suffixes, through a chain, and a direct `local` remote with a relative path;
   - a writer whose lock session is lost at any point of a run, and a second writer started then;
   - the protection statement for local-backed, alias-to-local, unresolved and provider remotes, with and without the rclone configuration;
   - verification with and without a provider hash, a stream that fails or is short, and what it writes;
   - a pin lost or a deadline passed at each listed boundary.
2. **The new mechanisms.** Check `_join`, `_local`, `off_machine`, the file lock in `Writer.run`, and `RcloneTarget._stream_sha256`.
3. **The stated limits.** Are they honestly stated, and must any of them be repaired within this increment's scope? The new ones are I-36 (writers on one host) and I-37 (a provider taken to be off the machine). The earlier ones are I-20, I-21, I-22, I-31 and I-33.
4. **Overall.** With all repairs, is increment 5 fit within its stated scope? Name anything still open, at any severity.

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 5 Fifth Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes;
3. any SERIOUS CHALLENGE;
4. the findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition for each of F-I5U-01 to F-I5U-05.

Then decide **PASS or NO-PASS for increment 5 within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. A limit stated as a claim limit and put to the owner is not by itself a NO-PASS; say whether you agree it is one.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Slice_1a_Core_Increment_5_Fifth_Repairs_Astra_Review.md`.
