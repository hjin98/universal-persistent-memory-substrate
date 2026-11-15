# UPMS Review Request: Second Repairs of Increment 5 (Optional Backup)

15 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review the repairs of your second review, `UPMS_Slice_1a_Core_Increment_5_Repairs_Astra_Review.md` (NO-PASS: SERIOUS CHALLENGE SC-I5R-01, F-I5R-01 to F-I5R-10), and decide as stated in §3.** The repairs, with their readings in `src/upms/README.md`:
- **SC-I5R-01:** the exclusive remote folder is now proposed as a binding in profile 0.55 §3.5, not cited from 0.54. The writer checks it before every run and refuses a remote folder that holds any name other than this instance's archive names (`target_not_exclusive`). The residual is stated (I-21).
- **F-I5R-01:** every `archive_copy` row lists its **claimed names**. A name is claimed only after it was seen absent under the archive lock, before anything is written under it, and the claim is withdrawn when the name turns out to be taken. Cleanup deletes only claimed names (I-22).
- **F-I5R-02:** aliases are checked in a preflight before any cleanup. The check covers every target any configuration revision named that has or may have copies, plus the due targets; rclone remotes of type `local` resolve to their path. Every member of an alias is refused (I-33).
- **F-I5R-03:** a direct upload claims its final name before the put. A remote copy that claimed any name becomes `provider_held` when cleaned up (I-22).
- **F-I5R-04:** a target is `effective` only while it has a `current` copy. The last attempt comes from an attempt outcome kept apart from the lifecycle state (I-29).
- **F-I5R-05:** the cut time is read before the snapshot is exported (I-29).
- **F-I5R-06:** a run is preflight, then cleanup, then the archive attempt. The attempt is admitted whole before it records anything, and every staged write is checked again (I-24, I-31).
- **F-I5R-07:** the pin is a session advisory lock that the build's own connection holds for the build's whole life (I-20).
- **F-I5R-08:** complete validation checks the manifest's schema, and discovery orders candidates inside each candidate's failure boundary (I-34).
- **F-I5R-09:** the payload set is checked against the database dump itself, read with `pg_restore` (I-34).
- **F-I5R-10:** the test restore also decrypts every sealed result record (I-34).

Everything here was written by Claude (Anthropic family); you are outside that family. The scope is unchanged. Restore steps 2 to 5, containment, deletion-copy states, the triggers and the `upms-backup` process stay out of scope, except where this code forecloses them.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run tests or mutants.

The author reports:
- 229 tests pass against PostgreSQL 16.15 over 127.0.0.1, 68 of them in `tests/test_backup.py`.
- The committed mutant record covers 46 mutants: 44 killed by their intended tests, 2 killed incidentally, none surviving.
- The first run of the 46 left five survivors. In each, a later guard caught what the mutated guard removed, so no test could tell them apart. Each now has a test that isolates its guard:
  - `r5_07`: the whole-attempt admission, which per-write checks masked;
  - `r5_12`: payload decryption, which the sealed-record check masked;
  - `s5_01`: the taken-name check before claiming, which the exclusive put masked;
  - `s5_02`: historical holders, which the configured-target term masked;
  - `s5_06`: the payload write check, which the next part's check masked.
- Two further mutants are killed only *incidentally*, by a test other than their intended one, and are left so:
  - `r5_01` (the runtime alias check), where device-and-inode detection catches the alias in its intended test;
  - `r5_11` (the payload-set check), where the snapshot-completeness check catches it.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `e84076cd6d851f3dcda6ef0afb8bf1f156486f2f4458c0ec47619d12bf98bad2` | Repository rules, authority |
| `workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` | Ratification: core 6.29, D4 0.48 and evidence 1.50 accepted-current |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§12.7) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` | Accepted D4 0.48 (governs the code) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` | Accepted evidence 1.50 |
| `workplans/active/UPMS_Owner_Decision_Cloud_Target_2026-11-15.md` | `efe8a4e8b0efd3ccb8cf20f6189270c8636f14c7b97fc5d30c580cdcb8195789` | Owner decision D-166 (Google Drive) |
| `workplans/active/UPMS_Gate0_Probe_P14_Provider_2026-11-15.md` | `c1d5d770784bae5334b31f192f10b19dacb3e1d3a021db33d1f7064bf0ba83d8` | Probe P-14 (provider behaviour; direct uploads only) |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_55.md` | `12c63d0552414f9696de402f61573b26fc67fd25effc2b544f36c9032301d30f` | Profile 0.55 (proposal; §3.5 exclusive remote folder, SC-I5R-01) |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_55_Change_History.md` | `0a2cf4b809d1b34f16d4ae7cfb8b98d0b9a98c951fa61f982601b6122655912e` | Change map 0.54 → 0.55 |
| `workplans/active/UPMS_Slice_1a_Core_Increment_5_Astra_Review.md` | `6f2857499775e93a81f0ee18b4a09e33abe5a9d218daf9308726aaee4d3e3345` | Your first review (F-I5B-01 to F-I5B-12) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_5_Repairs_Astra_Review.md` | `af72fd512e93c41c8b08a62bc3885b04112981ed42e78cd8318f9f07de56303f` | Your second review, being repaired |
| `src/upms/README.md` | `e010b5b68a0fe00ebaa8ecc6444c2f8db47104ed1ac0ff53ed94845507c39d93` | Implementation record: readings I-16 to I-34, both repair tables |
| `src/upms/archive.py` | `78b3a738fb13b1d9879702c708126319d254b435980a29b4f98806a2513e97ae` | Subject (repaired) |
| `src/upms/backup.py` | `53cad7171635798e6fba2af5159524225efbc7ca41c64dc03d75370f74c32f50` | Subject (repaired) |
| `src/upms/db/migrations/0002_backup.sql` | `f5426eb3c656e8cf97fcb9a1f21311d1b58eff4edc14c5d46e6517b3844eb4d5` | Subject (corrected in place, reading I-32) |
| `src/upms/recovery_log.py` | `af1f2b9ca62b1b788f7028bdcae83729de4fe632564ac57fb17a736170e4379e` | Subject |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` | Subject |
| `src/upms/errors.py` | `0631957ad95aa0b93c9d86adc5d9fa97382342fb223bd9bed982e322eda509c0` | Subject |
| `src/upms/db/migrate.py` | `201924eda76a72c9e70c741223a86827de0a184f44e0a88ac139111ec468232c` | Subject |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` | Context |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` | Context |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` | Context |
| `src/upms/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` | Context |
| `tests/test_backup.py` | `c4ccba09d0932c7ed1a5be6644c2fe726015c94eb0133383c32c122d9abec8ff` | Subject: 68 tests, 17 in class SecondRepairs |
| `tests/review_mutants.py` | `4c33b4eb9de7fb553014bc98f8520a52708f6a9f4895bc21b37890ee61c24656` | Subject: mutants b5_, r5_ and s5_ (46) |
| `tests/review_mutants_result_increment_5.md` | `feeb040405514fa6c2645fd7cd7153f84e384b2dc7fe6c504fb6a74bcf857920` | The mutant run's record: 44 of 46 killed by their intended tests, 2 incidental |
| `tests/README.md` | `141365608b7429dc8cb6c8a511a1503ad56a3ad080aa89ec60f76167f891ab74` | Tests: mapping to evidence cases |
| `tests/test_migrate.py` | `403d65f668499b487c57433264b274461d35082512d6ed759d51c28dee8f2e65` | Subject |
| `pyproject.toml` | `dd1c57d770673ca18c01824feb2372581329c5df21cd761c09c8d52717266fa6` | Subject |
| `probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` | Subject |

Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **Each repair.** Is your counterexample removed without a new one? Check in particular:
   - a name taken before the run, between listing and put, and between verify and move;
   - a crash with names claimed;
   - a stale or historical row at a shared place;
   - an rclone `local` remote over a local target;
   - an interrupted direct upload;
   - a failed remote attempt whose bytes became provider-held;
   - the cut time against a commit racing the export;
   - the reserve at each step;
   - a build that outlives its deadline;
   - a malformed manifest;
   - an omitted payload, consistent across manifest and dump;
   - a sealed record under a wrong key.
2. **The new mechanisms.** Check:
   - the claimed-name rules in `publish`, `recover` and `_abandon`;
   - the preflight's place model (`place_of`, `_places`) and what it cannot tell apart;
   - the exclusive-folder check and its stated residual;
   - the session-lock pin and `pinned()`;
   - `check_manifest` against the fields restore and discovery read;
   - `snapshot_payload_units`.
3. **Profile 0.55.** Is the §3.5 row a sound proposed binding, and is what it leaves to the owner stated?
4. **Overall.** With all repairs, is increment 5 fit within its stated scope? Name anything still open, at any severity. Where a residual is better stated as a claim limit than repaired, say so.

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 5 Second Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes;
3. any SERIOUS CHALLENGE;
4. the findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition for SC-I5R-01 and each of F-I5R-01 to F-I5R-10.

Then decide **PASS or NO-PASS for increment 5 within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Slice_1a_Core_Increment_5_Second_Repairs_Astra_Review.md`.
