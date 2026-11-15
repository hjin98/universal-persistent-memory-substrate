# UPMS Review Request: Slice 1a-core Increment 5, Optional Backup (Archives, Targets, Protection Statement)

15 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review increment 5 of the Slice 1a-core implementation and decide as stated in §3.** It realizes part of the accepted D4 0.48 §14.5, §14.4 step 1 and §15 (core 6.29 §12.7; D-163 to D-167):
- schema version 2;
- the optional off-site log copy (modes `archive` and `none`) and the log kinds `backup_config` and `archive_copy`;
- the recovery kit and signing key;
- the archive build: snapshot and cut, payloads under the archive pin, keys, the decision-closed log prefix with its deadline and closure, and configuration;
- the archive format: tar, zstd, `age` and an Ed25519 outer signature;
- validation in §14.4 step 1's order, and a test restore into a scratch database;
- configuration and inventory as log-first operations;
- local, declared and rclone targets with the publication protocol, crash recovery and the copy policies;
- discovery, and the protection statement.

Everything here was written by Claude (Anthropic family), which cannot accept its own work; you are outside that family. Restore itself (§14.4 steps 2 to 5), containment (§14.6), deletion-copy states, the triggers and the separate `upms-backup` process are **not** in this increment. They are listed in `src/upms/README.md` and are out of scope, except where this code forecloses or contradicts a later contract.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run tests.

The author reports:
- All 196 tests pass against PostgreSQL 16.15, 35 of them new. The test cluster listened on 127.0.0.1, because the author's sandbox forbids Unix sockets.
- The remote-target tests use rclone v1.76.0's `local` backend as a stand-in for a provider.
- The retained P-1 migration result predates schema version 2 and has not been rerun.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `e84076cd6d851f3dcda6ef0afb8bf1f156486f2f4458c0ec47619d12bf98bad2` | Repository rules, authority |
| `workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` | Ratification: core 6.29, D4 0.48 and evidence 1.50 accepted-current |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§12.7 governs backup) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` | Accepted D4 0.48 (governs the code) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` | Accepted evidence 1.50 (§4.13, BK-1 to BK-10) |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_54.md` | `c3390717a0fb21889274b7d0b8d0512af0b4a251e8ffc5110b0b87602b7eae8c` | Profile 0.54 (proposal) |
| `workplans/active/UPMS_Gate0_Probe_P14_Provider_2026-11-15.md` | `c1d5d770784bae5334b31f192f10b19dacb3e1d3a021db33d1f7064bf0ba83d8` | Probe P-14 on Google Drive: provider behaviour the remote target relies on |
| `src/upms/README.md` | `d636455260fa72e228d21c68ba6cea6761f6b8fa7a93dfef21fee921cc4c0c17` | Implementation record: increment 5, readings I-16 to I-29, not-yet-implemented list |
| `src/upms/archive.py` | `5b01f83ad8d4be6d82f722e514f9e9abdb8b68f5e26b80dd4794785e07004f67` | Subject (new) |
| `src/upms/backup.py` | `c66a84f1d4f8fece1f7c6e5154125e7558bfcada9ef04e802017f1f39450f210` | Subject (new) |
| `src/upms/db/migrations/0002_backup.sql` | `97806eae47b48aa493707230bb959f25010f63c78ba07ee3b3796bddf64d18d0` | Subject (new) |
| `src/upms/recovery_log.py` | `af1f2b9ca62b1b788f7028bdcae83729de4fe632564ac57fb17a736170e4379e` | Subject (changed: optional off-site copy, two kinds) |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` | Subject (changed: named secrets, scope-key export) |
| `src/upms/errors.py` | `0631957ad95aa0b93c9d86adc5d9fa97382342fb223bd9bed982e322eda509c0` | Subject (changed: six codes) |
| `src/upms/db/migrate.py` | `201924eda76a72c9e70c741223a86827de0a184f44e0a88ac139111ec468232c` | Subject (changed: migration 2) |
| `src/upms/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` | Context (unchanged): log-first operations the new handlers run through |
| `src/upms/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` | Context (unchanged) |
| `src/upms/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` | Context (unchanged) |
| `src/upms/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` | Context (unchanged) |
| `src/upms/bootstrap.py` | `eae17ba4dc658c8dc481a7c3bc06761959fac02f272abc3f3f52fd9e397c5430` | Context (unchanged) |
| `src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` | Context (unchanged) |
| `tests/test_backup.py` | `2b43d12e4a3676fc74441f59d7fcaba8d6401761986ce9859f8ce4189f2b60d6` | Subject (new): 35 tests |
| `tests/test_migrate.py` | `403d65f668499b487c57433264b274461d35082512d6ed759d51c28dee8f2e65` | Subject (changed for schema version 2) |
| `tests/README.md` | `74c3c709f5efcf061575b74e2c8480f77f781bf2753dca5c5af51bfe95592af2` | Tests: mapping to evidence cases |
| `tests/base.py` | `89eac2690095a17f91acfe29691f34dcc2b7cb9556272a99f6ff256d72bd0477` | Context (unchanged) |
| `pyproject.toml` | `dd1c57d770673ca18c01824feb2372581329c5df21cd761c09c8d52717266fa6` | Subject (changed: pyrage, zstandard) |
| `probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` | Subject (changed: two pins) |

Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **Conformance to D4 0.48 §14.5** for what this increment claims. Check in particular:
   - the cut and the snapshot;
   - whether the pin covers every removal it must;
   - the decision-closed prefix: `P = H` before any wait, one deadline, the frozen `P` and `undecided[]`;
   - the closure carried in the inventory and in the `archive_copy` entries;
   - the publication protocol: never over a name, verification before `current`, the old copy deleted only after the new `current` record, and at least one complete recorded copy after a crash at any point;
   - single and dated policy, and the disk reserve;
   - the outer signature and validation order, and discovery's complete validation;
   - the protection statement's warnings.
2. **The kit and keys (§15).** Is the recovery private key ever written by UPMS? Does a restored instance keep the original signing key? Does a new recovery key pair leave earlier archives on their key?
3. **Log modes (§14.2).** With no off-site copy, is every entry decided with local durability only, and is nothing lost from the replica-enabled path?
4. **Readings I-16 to I-29.** Does any change D4, rather than concretize it? Any that does goes back to D4, not into the code.
5. **Forward compatibility.** Does anything here foreclose restore's contract (§14.4 steps 2 to 5, §14.6), the deletion-copy states (§12.6), or the separate `upms-backup` process?
6. **Security and confidentiality** (§3.2, core §5.6):
   - What reaches a target, a name, the manifest or a log entry?
   - The rclone configuration handling.
   - Tar extraction safety.
7. **Tests.** Does each test show what `tests/README.md` claims for it? Are claims scoped where the test is partial?

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 5 Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes;
3. any SERIOUS CHALLENGE;
4. the findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 5 within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Slice_1a_Core_Increment_5_Astra_Review.md`.
