# UPMS Review Request: Eighth Repairs of Increment 5 (Optional Backup)

18 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review the repairs of your eighth review, `UPMS_Slice_1a_Core_Increment_5_Seventh_Repairs_Astra_Review.md` (NO-PASS: F-I5X-01 to F-I5X-04 blocking; F-I5W-02 closed, F-I5W-01 closed on a complete copy only), and decide as stated in §3.** All four repairs are in `_snapshot_config` and the new `_sweep_snapshots`, with reading I-38 in `src/upms/README.md`:
- **F-I5X-01:** any failure to make a complete, checked copy now returns `(None, None)`. The run then has **no** configuration, so every remote is unresolved and refused. The original path is never passed on, whatever it becomes later in the run.
- **F-I5X-02:** the copy is written in full. A partial write is resumed, and a write that returns no progress or fails gives no copy. The original is read to the size its descriptor reported, and a mismatch also gives no copy. The written size is checked before handover.
- **F-I5X-03:** from the moment its directory exists, the helper removes the copy on every failure before handover (`handed_over`). After handover the run removes it when it ends, as before. The directory is now named `.upms-run-⟨tenant⟩-⟨8⟩`. At its start, under the archive lock and before it copies, a run removes its own tenant's leftovers beside the configuration, and only those: a removal that failed, or a killed run's copy.
- **F-I5X-04:** the original is opened with `O_NONBLOCK` (and `O_NOCTTY`) as well as `O_NOFOLLOW`, so a FIFO does not wait for a writer. The descriptor's type, owner and mode are then checked as before.
- I-38 also states that the configuration's directory being private to `upms-backup` and outside the data directory is a deployment precondition, not checked.

Everything here was written by Claude (Anthropic family); you are outside that family. The scope is unchanged. Restore steps 2 to 5, containment, deletion-copy states, the triggers and the `upms-backup` process stay out of scope, except where this code forecloses them.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run tests or mutants.

The author reports:
- 267 tests pass against PostgreSQL 16.15 over 127.0.0.1, 106 of them in `tests/test_backup.py`.
- The committed mutant record covers 86 mutants: 85 killed by their intended tests, 1 killed incidentally, none surviving. `r5_11` (the payload-set check) is still killed only incidentally, by the consistent-omission test, as in the last six rounds. The six `x8_` mutants each undo one repair: the rejection of a configuration that fails its check at the copy (`x8_01_rejected_falls_back`), the rejection of a missing one (`x8_01_missing_falls_back`), the resumed and checked write (`x8_02_short_write_unchecked`), the cleanup before handover (`x8_03_no_cleanup_before_handover`), the sweep of this tenant's leftovers (`x8_03_no_sweep`) and the non-blocking open (`x8_04_open_waits`).
- `test_x01_a_configuration_rejected_at_the_copy_stays_rejected` builds your trajectory twice: a configuration that is mode 0644, or missing, when the run copies it. In each case `_preflight` is wrapped to make the file valid (created, mode 0600) just before the real preflight runs. A remote target under the off-machine stand-in is refused `target_unavailable`, nothing reaches its folder and no copy remains.
- `test_x02_a_short_write_is_resumed_and_a_failed_write_gives_no_copy` makes the first write short by one byte, so the prefix is still a valid configuration. It checks that the copy equals the original. It then makes a write fail with ENOSPC after half the bytes, and checks for `(None, None)` with nothing left behind.
- `test_x03_a_failed_copy_leaves_nothing_and_the_next_run_sweeps` fails `fsync`, then the creating `open`, after the directory exists, and checks that nothing is left. It then plants a leftover of this tenant and one of another tenant, and checks that a run removes only the first.
- `test_x04_a_fifo_configuration_does_not_hold_the_run` puts a mode-0600 FIFO with no writer in the configuration's place. It checks that the helper returns `(None, None)` within 10 seconds.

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
| `workplans/active/UPMS_Slice_1a_Core_Increment_5_Fourth_Repairs_Astra_Review.md` | `fb7f1463ad58911513094fb7db4c6680cfd01adc885a2575585bc25ec34ac8f8` | Your fifth review (F-I5U-01 to F-I5U-05) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_5_Fifth_Repairs_Astra_Review.md` | `afbee624c8afc80426e20ad28f92657b05a57b3377a10b7dc8ae585d9229fb06` | Your sixth review (F-I5V-01 to F-I5V-04) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_5_Sixth_Repairs_Astra_Review.md` | `f105c9ed4c1a6ba63dcf675349214979fa7a1e18b0de970a5a97f32e461098ef` | Your seventh review (F-I5W-01, F-I5W-02) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_5_Seventh_Repairs_Astra_Review.md` | `6081a9e5b72e8246fda2f5c45c5f9a02f5838768c5f91730eed0533baa81793b` | Your eighth review, being repaired |
| `src/upms/README.md` | `8af67c4c7e97dd2b8d6aece1d0035ffbef77c379a01d3aa3611d63febfa5d81e` | Implementation record: readings I-16 to I-38, the eight repair tables |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` | Subject |
| `src/upms/backup.py` | `65ec9b9679b648bfe63e06438855c6da9636364184256a636dcd4e90886e4591` | Subject (repaired) |
| `src/upms/db/migrations/0002_backup.sql` | `8676c23adf23bdb3fcb6f5b7020b1e97fcd25aedae58bc4fa3be2022832b8d0c` | Subject |
| `src/upms/recovery_log.py` | `af1f2b9ca62b1b788f7028bdcae83729de4fe632564ac57fb17a736170e4379e` | Subject |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` | Subject |
| `src/upms/errors.py` | `0631957ad95aa0b93c9d86adc5d9fa97382342fb223bd9bed982e322eda509c0` | Subject |
| `src/upms/db/migrate.py` | `201924eda76a72c9e70c741223a86827de0a184f44e0a88ac139111ec468232c` | Subject |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` | Context |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` | Context |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` | Context |
| `src/upms/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` | Context |
| `tests/test_backup.py` | `e621ae3e8e90d0d6e22dcce98c1d544842565041b51f2c04cd9f70d2214fe0b5` | Subject: 106 tests, 4 in class EighthRepairs |
| `tests/review_mutants.py` | `12a1b3be3da1a5ff9c97f9c13bb2b0ce831d699b55b0bc21c30d4d8ee70787ae` | Subject: mutants b5_, r5_, s5_, t5_, u5_, v5_, v6_, w7_ and x8_ (86) |
| `tests/review_mutants_result_increment_5.md` | `c41fd29737cf3b4d0589958763a3a9551910b2621c7ca8c9a0232acb6b8e767c` | The mutant run's record: 85 of 86 killed by their intended tests, 1 incidental |
| `tests/README.md` | `8ee4935e7a1f260213c241f610062cb85611694e39b52d6ff31dd2b5b7406e31` | Tests: mapping to evidence cases |
| `tests/test_migrate.py` | `403d65f668499b487c57433264b274461d35082512d6ed759d51c28dee8f2e65` | Subject |
| `pyproject.toml` | `dd1c57d770673ca18c01824feb2372581329c5df21cd761c09c8d52717266fa6` | Subject |
| `probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` | Subject |

Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **Each repair.** Is your counterexample removed without a new one? Check in particular:
   - every path out of `_snapshot_config`: that none returns a usable path except a complete, checked copy, and that none leaves a copy behind except where removal itself fails;
   - the sweep: that it can remove only this tenant's own copies (the name pattern, `lstat`, the directory check), what it does when another run of the tenant could own one (reading I-36), and whether it can follow a symbolic link or remove anything outside such a directory;
   - that the FIFO repair leaves the descriptor checks intact, and what `O_NONBLOCK` changes for a regular file's reads.
2. **The new mechanisms.** Check `_snapshot_config`, `_sweep_snapshots`, and the order in `_run` (sweep, copy, `_run_with`, removal).
3. **The stated limits.** Are they honestly stated, and must any be repaired within this increment's scope? Changed: I-38. The earlier ones: I-20, I-21, I-22, I-31, I-33, I-36 and I-37.
4. **Overall.** With all repairs, is increment 5 fit within its stated scope? Name anything still open, at any severity.

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 5 Eighth Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes;
3. any SERIOUS CHALLENGE;
4. the findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition for each of F-I5X-01 to F-I5X-04, and for F-I5W-01.

Then decide **PASS or NO-PASS for increment 5 within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. A limit stated as a claim limit and put to the owner is not by itself a NO-PASS; say whether you agree it is one.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Slice_1a_Core_Increment_5_Eighth_Repairs_Astra_Review.md`.
