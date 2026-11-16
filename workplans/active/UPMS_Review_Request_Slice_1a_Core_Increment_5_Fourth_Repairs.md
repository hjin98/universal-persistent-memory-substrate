# UPMS Review Request: Fourth Repairs of Increment 5 (Optional Backup)

15 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review the repairs of your fourth review, `UPMS_Slice_1a_Core_Increment_5_Third_Repairs_Astra_Review.md` (NO-PASS: F-I5T-01 to F-I5T-07), and decide as stated in §3.** The repairs, with their readings in `src/upms/README.md`:
- **F-I5T-01:** the writer now applies the exclusive-folder rule to **local** target folders as well as remote ones, and checks it before every run (`target_not_exclusive`). This is an implementation restriction beyond profile 0.55 §3.5's text. It is put to the owner with §3.5. The remaining limits are stated as claim limits:
  - a writer that replaces a name between the header check and the deletion;
  - a file that begins with this archive's header followed by other bytes, which is taken as this archive's (I-21, I-22).
- **F-I5T-02:** a claimed name that still exists and is not proven to be this archive's is **kept**, whatever it holds. The copy is recorded `failed`, *may exist*, `ownership_unproven`, with the kept names still claimed (I-22).
- **F-I5T-03:** the place check now catches the remotes that slipped past it.
  - **Alias remotes** are followed to what they name.
  - **Wrapper backends** (union, combine, crypt, chunker, hasher, compress, cache), on-the-fly and connection-string remotes, unknown remotes and a missing configuration all leave a remote **unresolved**.
  - **An unresolved identity** that is configured or may hold copies refuses every due target, local ones included (I-33).
- **F-I5T-04:** the preflight detects rebinding with configuration's own rule (`_binding`). The physical place stays a separate alias check (I-35).
- **F-I5T-05:** every copy written to local storage is admitted before it is claimed. Local storage includes rclone remotes that resolve to a local directory.
  - A copy inside the data directory is checked against the allocation and the volume.
  - A copy outside it on the same device is checked against the host volume.
  - Each copy is checked after the earlier copies of the run (I-31).
- **F-I5T-06:** the build checks its deadline and pin before key export and before the prefix wait (I-20).
- **F-I5T-07:** the summaries are reconciled with the code:
  - `pinned()` and the dump estimate;
  - I-24's failed-attempt scope (every due target);
  - the `Target` protocol;
  - the protection statement now lists unproven remnants of targets that are no longer configured (`unconfigured_unproven_remnants`).

Everything here was written by Claude (Anthropic family); you are outside that family. The scope is unchanged. Restore steps 2 to 5, containment, deletion-copy states, the triggers and the `upms-backup` process stay out of scope, except where this code forecloses them.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run tests or mutants.

The author reports:
- 249 tests pass against PostgreSQL 16.15 over 127.0.0.1, 88 of them in `tests/test_backup.py`.
- The committed mutant record covers 65 mutants: 64 killed by their intended tests, 1 killed incidentally, none surviving. `r5_11` (the payload-set check) is still killed only incidentally, by the consistent-omission test, as in the last two rounds.
- Four earlier mutants were re-anchored to the repaired code, and each still undoes the rule it names:
  - `s5_sc_shared_folder_accepted`;
  - `t5_02_rebound_target_runs`;
  - `t5_03_provider_type_ignored`, which now keeps the unresolved term so that it isolates the type restriction;
  - `t5_04_local_publish_unadmitted`.
- `test_03_two_remotes_of_one_provider_type_are_refused` now uses two WebDAV remotes that are never contacted. The two alias remotes it used before resolve to one directory, which made them equal places.
- Test classes that configure rclone remotes now pass their rclone configuration to every run. Without it, their earlier remotes are unresolved, and the new rule refuses every target.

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
| `workplans/active/UPMS_Slice_1a_Core_Increment_5_Third_Repairs_Astra_Review.md` | `b5303856db11c1bf682b982b13689e106c25b5d642c44e19cdbbf4e7fc5d951b` | Your fourth review, being repaired |
| `src/upms/README.md` | `83b995f9f67cc91c892ad4c71d7b995cfb9e448a096711c2b369de3d12904916` | Implementation record: readings I-16 to I-35, the four repair tables |
| `src/upms/archive.py` | `1b929c5a59163ccbc250a28ee6aca997eb13b13f92aa84d997baeb95ebf5e6ac` | Subject (repaired) |
| `src/upms/backup.py` | `1a3b030562e9a43f2d605bf88226fbbfadf9c72f6a20ca2f017ded3e4ae34e7e` | Subject (repaired) |
| `src/upms/db/migrations/0002_backup.sql` | `f5426eb3c656e8cf97fcb9a1f21311d1b58eff4edc14c5d46e6517b3844eb4d5` | Subject |
| `src/upms/recovery_log.py` | `af1f2b9ca62b1b788f7028bdcae83729de4fe632564ac57fb17a736170e4379e` | Subject |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` | Subject |
| `src/upms/errors.py` | `0631957ad95aa0b93c9d86adc5d9fa97382342fb223bd9bed982e322eda509c0` | Subject |
| `src/upms/db/migrate.py` | `201924eda76a72c9e70c741223a86827de0a184f44e0a88ac139111ec468232c` | Subject |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` | Context |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` | Context |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` | Context |
| `src/upms/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` | Context |
| `tests/test_backup.py` | `e046ace187400f2dc686736c9fdbb2df504b4db90bb11e3d3847675a1ece19e5` | Subject: 88 tests, 9 in class FourthRepairs |
| `tests/review_mutants.py` | `ccf1a228fb2e656723d63a1472a8748da49500370702503e9bf048c2ec204e1b` | Subject: mutants b5_, r5_, s5_, t5_ and u5_ (65) |
| `tests/review_mutants_result_increment_5.md` | `be75f5e7408eca844f395e4de7c7dce329c06ecb4b4e159a0cd2e06f1cb36ccc` | The mutant run's record: 64 of 65 killed by their intended tests, 1 incidental |
| `tests/README.md` | `38292d3fbaf00b3fc53c1dd1ef0bb4540c7c57001694ebc96225288070703e20` | Tests: mapping to evidence cases |
| `tests/test_migrate.py` | `403d65f668499b487c57433264b274461d35082512d6ed759d51c28dee8f2e65` | Subject |
| `pyproject.toml` | `dd1c57d770673ca18c01824feb2372581329c5df21cd761c09c8d52717266fa6` | Subject |
| `probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` | Subject |

Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **Each repair.** Is your counterexample removed without a new one? Check in particular:
   - a damaged, truncated or foreign file under a claimed name, and what becomes of it in later runs and after the target leaves the configuration;
   - an unresolved holder, and a due target of each kind;
   - alias chains, wrappers, and mixed direct and wrapped forms of one directory;
   - a class or locator change past validation;
   - publication to local storage inside the allocation, beside it on the host volume, and through an rclone local remote;
   - a pin lost or a deadline passed at each step boundary.
2. **The new mechanisms.** Check:
   - `_resolve`, `storage_dir` and `physical_place` against rclone's remote syntax;
   - the preflight's comparison;
   - the local exclusive-folder check and what it refuses that it need not;
   - `_on_host_volume`.
3. **The stated limits.** Are they honestly stated, and must any of them be repaired within this increment's scope?
   - I-20: the bound holds between steps.
   - I-21 and I-22: the local exclusive folder, the replacement window, and header imitation.
   - I-31: the reserve is observed, not reserved.
   - I-33: one remote per provider type.
4. **Overall.** With all repairs, is increment 5 fit within its stated scope? Name anything still open, at any severity.

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 5 Fourth Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes;
3. any SERIOUS CHALLENGE;
4. the findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition for each of F-I5T-01 to F-I5T-07.

Then decide **PASS or NO-PASS for increment 5 within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. A limit stated as a claim limit and put to the owner is not by itself a NO-PASS; say whether you agree it is one.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Slice_1a_Core_Increment_5_Fourth_Repairs_Astra_Review.md`.
