# UPMS Review Request: Repairs of the Increment 5 Review (Optional Backup)

15 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review the repairs of your review `UPMS_Slice_1a_Core_Increment_5_Astra_Review.md` (NO-PASS, F-I5B-01 to F-I5B-12), and decide as stated in §3.** The repairs, with their readings in `src/upms/README.md`:
- **F-I5B-01:** configuration refuses two targets naming one place; a run refuses a second target on the same device and inode; a name found taken is `name_exists` and is never deleted (I-21, I-22).
- **F-I5B-02:** one advisory lock per tenant over recovery, build, publication and policy deletion. Remote puts and moves add `--ignore-existing`, and the remote folder is required to be exclusive to the instance (I-21).
- **F-I5B-03:** the key part is encrypted to the recovery key in memory before it is written (I-18).
- **F-I5B-04:** kit activation is two-phase, with a confirmation code derived from the recovery private key (I-30).
- **F-I5B-05:** inventory rows say whether bytes *may exist*. Cleanup deletes only owned names, verifies by listing, retries, and records `provider_held` where a remote target received bytes (I-22).
- **F-I5B-06:** the cut time is the loss boundary; only surviving copies count; the declared-only row; closure in every projection (I-29).
- **F-I5B-07:** allocation-aware admission before any record, and before each staged part (I-31).
- **F-I5B-08:** the build aborts before its pin lapses, `pg_dump` included; the pin records the exact cut and is tenant-wide (I-20).
- **F-I5B-09:** closed closure shapes, and immutable copy fields checked before logging (I-23).
- **F-I5B-10:** names are hints, and every candidate's failure is isolated.
- **F-I5B-11:** the manifest binds the payload set.
- **F-I5B-12:** the test restore decrypts every payload with the archived keys.

Everything here was written by Claude (Anthropic family); you are outside that family. The scope is unchanged: restore steps 2 to 5, containment, deletion-copy states, the triggers and the `upms-backup` process remain out of scope, except where this code forecloses them.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run tests or mutants.

The author reports:
- 212 tests pass against PostgreSQL 16.15 over 127.0.0.1.
- The committed mutant record shows 32 of 32 killed by their intended tests.
- Four mutants of the first run survived and were reworked: two were equivalent to the code (the old copy cannot be deleted before the new `current` record, and the one-copy guard of the off-site head is redundant), and two tests were sharpened (the alias is refused as an alias; a commit lands between the pin and the snapshot).

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `e84076cd6d851f3dcda6ef0afb8bf1f156486f2f4458c0ec47619d12bf98bad2` | Repository rules, authority |
| `workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` | Ratification: core 6.29, D4 0.48 and evidence 1.50 accepted-current |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§12.7) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` | Accepted D4 0.48 (governs the code) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` | Accepted evidence 1.50 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_54.md` | `c3390717a0fb21889274b7d0b8d0512af0b4a251e8ffc5110b0b87602b7eae8c` | Profile 0.54 (proposal; §3.5 for the remote folder) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_5_Astra_Review.md` | `6f2857499775e93a81f0ee18b4a09e33abe5a9d218daf9308726aaee4d3e3345` | Your review being repaired |
| `src/upms/README.md` | `372dd235e262e29b82f8078b20cc47a24711dc3ec6352b7294f80624c758c273` | Implementation record: readings I-16 to I-32, repair table for increment 5 |
| `src/upms/archive.py` | `eeaaffac933f2dcbc685d2de609682148a7d61041fc649fb5713546ba5818738` | Subject (repaired) |
| `src/upms/backup.py` | `7c048898f7bd00c5f552219c09e36f71aaedb66f9264e5280f57b5819a3fa9de` | Subject (rewritten) |
| `src/upms/db/migrations/0002_backup.sql` | `6dfd474f9548851cec4bda747474be1a308b924851011d1265b611e49fd14420` | Subject (corrected in place, reading I-32) |
| `src/upms/recovery_log.py` | `af1f2b9ca62b1b788f7028bdcae83729de4fe632564ac57fb17a736170e4379e` | Subject (unchanged since your review) |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` | Subject (unchanged since your review) |
| `src/upms/errors.py` | `0631957ad95aa0b93c9d86adc5d9fa97382342fb223bd9bed982e322eda509c0` | Subject (unchanged) |
| `src/upms/db/migrate.py` | `201924eda76a72c9e70c741223a86827de0a184f44e0a88ac139111ec468232c` | Subject (unchanged) |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` | Context (unchanged) |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` | Context (unchanged) |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` | Context (unchanged) |
| `src/upms/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` | Context (unchanged) |
| `tests/test_backup.py` | `f8dfb81058c7a26f57a624cc9385202ff955be798d4bd742021b030645bf5cdf` | Subject: 51 tests, 16 new in class Repairs |
| `tests/review_mutants.py` | `e25c893e7bef3e2c147f0bb94c6d96806c04e541fad0acc29972a2d339eb8acd` | Subject: mutants b5_ (claimed rules) and r5_ (one per repair) |
| `tests/review_mutants_result_increment_5.md` | `b8553fe73474853855bd53b4ac2a19988e94c7b7df61f4d2cfb1d177d23388cc` | The mutant run's record: 32 of 32 killed by their intended tests |
| `tests/README.md` | `8b736f7b0922fdef64d4834640757675ed6ec3bc75c686836216a06e91e214a6` | Tests: mapping to evidence cases |
| `tests/test_migrate.py` | `403d65f668499b487c57433264b274461d35082512d6ed759d51c28dee8f2e65` | Subject (unchanged since your review) |
| `pyproject.toml` | `dd1c57d770673ca18c01824feb2372581329c5df21cd761c09c8d52717266fa6` | Subject (unchanged) |
| `probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` | Subject (unchanged) |

Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **Each repair.** Is your counterexample removed without a new one? Check in particular:
   - two locators naming one place, and a configuration written past validation;
   - overlapping runs;
   - a process kill at each build step, and what staging then holds;
   - a crash before and after kit activation;
   - a failed direct upload whose deletion fails;
   - a copy that leaves `current`;
   - the reserve after an interrupted run;
   - a slow `pg_dump`;
   - contradictory closure;
   - an impossible name date;
   - a missing payload member;
   - a wrong scope key.
2. **The new mechanisms.** Check:
   - the archive lock's scope and its interaction with the commit lock;
   - the *may exist* state machine, `TRANSITIONS`;
   - the exclusive-folder requirement for remote targets, as a reading (does it change D4?);
   - the confirmation code;
   - the admission estimate.
3. **Overall.** With all repairs, is increment 5 fit within its stated scope? Name anything still open, at any severity.

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 5 Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes;
3. any SERIOUS CHALLENGE;
4. the findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition for each of F-I5B-01 to F-I5B-12.

Then decide **PASS or NO-PASS for increment 5 within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous review.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Slice_1a_Core_Increment_5_Repairs_Astra_Review.md`.
