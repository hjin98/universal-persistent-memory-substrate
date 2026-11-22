# UPMS Gate 0 Probe P-8: Scope-Key Wrap, Rotation, Destruction and Inventory on the Local Key Store, Library Level, 21 November 2026

21 November 2026 (America/Chicago; 22 November 03:20 UTC) · run and written by Claude (AI, Opus 5.5) under the owner's delegation (D-147) and the owner's instructions "Build rotation first" and "Continue working autonomously", after Astra's fourth-round PASS of increment 7, which also found the probe fit for one bounded library-level run · **evidence record, not authority**: it accepts nothing and passes no gate

**P-8 passed at library level on this run, within the limits saved with its result.** P-8 is defined by the ratified profile 0.60 §6 (`UPMS_Pilot_Profile_Binding_Candidate_0_60.md`, SHA-256 `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc`). Its pass condition reads: "Unwrap denied when the KMS is down, with barriers still enforced; every copy found is in the inventory, and none is missing from the search".

The run used:
- the bound key store of archive mode (`LocalKeyStore`, profile §3.6, option c), which is not a qualifying KMS;
- a `local` archive target;
- a `remote` target through rclone's `local` backend, standing in for Google Drive.

Nothing left the machine. Provider-held remote copies are listed by the inventory but cannot be searched, so "none is missing from the search" holds for every copy that was searchable (§4).

Whether this library-level run counts as P-8's evidence for Gate 0 is the owner's decision (§6). D-174 binds only the P-13 run. There is still no daemon, socket or front end.

## 1. Setup

| Item | Value |
| --- | --- |
| Script | `probes/gate0/p8_kms.py`, SHA-256 `3847a04693857bfd734bfa07515b5f256b55dc1feda9777081475a086d558c4a`, the file Astra found fit to run (`UPMS_Slice_1a_Core_Increment_7_Third_Repairs_Astra_Review.md`, `cac6b8d75a5f04dcf8b24e4acda380d4cfdf69de2e20736b4b941e8e94856996`, §6). It imports helpers from `p13_stage1_round_trip.py` (`39f72b3c6d940c49a2081a7c1173a9b1143497cfc212b0eecd59e2e66fc06348`, unchanged) |
| Tests | `probes/gate0/test_p8_kms.py`, `98c4428a37477376cc4b1a919d4c36a0f5f7577c813ff4b7770ee2b388b08cba`: 22 tests OK before the run |
| Code under test | Increment 7 as Astra passed it, commit `5182a48` (the PASS commit; its only change after `b482042` was a README wording fix). `src/upms/keys.py` `c16cb4f7ab6d66bb42185d1b8ca0e9c75ca53c0347f5bdc31010f8dd1798369a`, `crypto.py` `51480226322350e2643584758860b83b5b4d391ba2bb5fb0b67149a471b1883a`, `backup.py` `37020f7814ac4a04cb8f7df07f38da2a372bac348a688eb1744aa24c8a53f294`, `archive.py` `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6`, `capture.py` `9cce27790bc0fae4bef5832bfec3ce19ff8f50206055de052c34054dbd2c3a98`, `release.py` `79c34a1fd136522b3caf0843ada23b9b3c43453f4083696203d14cb7bc8ef15b`, `db/migrations/0005_scope_keys.sql` `0e26b7f9a2acafbab326e0ed9ed3685a8aa4699a5416690282a8a7e37d753407` |
| Suite | 335 tests OK; the 24 `c7_` mutants were all killed by their intended tests (`tests/review_mutants_result_increment_7c.md`) |
| Run | One run, 22 November 2026 03:20:34 to 03:23:19 UTC (2 min 45 s), by the author in the sandbox: `ORT_DISABLE_TELEMETRY=1 .dev/env/bin/python -I probes/gate0/p8_kms.py --workdir .dev/p8-work`, default parameters (200 units before the rotation, 20 after), exit status 0. The work directory was removed at the end |
| rclone | `rclone v1.76.0` on the author's PATH, `local` backend only; the owner's configuration was not used |
| Output | `probes/gate0/results/p8.json`, SHA-256 `971c11d3d3ef8dc7bf447eaa1e3d1d60b4e2e67f4bde81819d0196731edb60a0`, kept as printed. It names no local path |
| Data | Synthetic test units only; the owner's memory content was not touched |

The smoke runs of the earlier review rounds used the same parameters on earlier revisions of the code. They are not this run, and none was selected as the run of record: this is the only run of the reviewed script.

## 2. Procedure

The steps are those of the script's docstring:
1. capture test units through the real capture path;
2. wrap and unwrap;
3. archive A1 to both targets;
4. rotate the scope key, rewrapping every key version;
5. attempt destruction while archive copies may exist;
6. abort a rotation after every row is rewritten;
7. destroy a version cut into no archive, while its KMS removal fails, then complete the destruction;
8. take a test restore of A3;
9. take the KMS down;
10. run a last rotation;
11. after a checkpoint, search every store, backup and cache, and compare the search with `keys.inventory_copies` both ways. The expected archive holders come from the probe's own record of what it wrote.

## 3. Observations

### 3.1 Checks

Every one of the 13 checks held, and `reasons` is empty.

| Check | Observation |
| --- | --- |
| `wrap_unwrap` | 200 of 200 units opened |
| `rotate` | version 2 live and version 1 retired; 407 wrapped forms rewritten; 220 of 220 units opened afterwards |
| `destruction_deferred_while_a_copy_may_exist` | With both A1 copies, deferred `archive_copies` (holders: remote `provider_held`, local `replaced`). After A2, deferred `archive_copies` by the remote's `provider_held` copy alone (F-I7-02) |
| `aborted_rotation_leaves_no_usable_candidate` | Stopped after all 455 rows were rewritten under the candidate (455 forms). The candidate is `abandoned` and no longer in the KMS; keys and scope unchanged; 220 of 220 units opened |
| `destroy` | Version 4, cut into no archive: present after the commit while its KMS removal failed (`kms_removed` false); then completed, absent from the KMS, state `destroyed`. Its old form no longer unwraps, and 220 of 220 units opened |
| `archive_after_rotations_restores_every_key` | A3's test restore succeeded with no scope key missing |
| `unwrap_denied_when_down` | 220 of 220 unwraps denied `payload_unavailable{kms}` |
| `barriers_enforced_when_down` | A cached key was served before a barrier and refused after it. A release barrier advanced its epoch and fenced the older right (send refused `release_revoked`) |
| `rotation_refused_when_down` | Refused, changing nothing |
| `reads_resume` | 220 of 220 units opened after the KMS returned |
| `search_reached_each_kind_of_copy` | The database, PostgreSQL's files, the instance's files, both targets' archives and the key cache were each searched and produced matches |
| `every_copy_found_is_listed` | 0 unlisted copies |
| `none_missing_from_the_search` | 0 listed copies missing from the search, excluding the provider-held copies (§4) |

### 3.2 Inventory and search

| Quantity | Value |
| --- | --- |
| Units | 220 |
| Expected archive holders (probe's own record) | 860, each listed exactly once |
| Aborted-rotation forms found | 220 |
| Expired cache copies found | 1 (of 2 cache entries) |
| Listed but inaccessible | 420 (provider-held remote archive copies) |
| Places searched | 42 database tables; PostgreSQL files: 1,390 heap, 2 WAL, 86 other; 232 instance files; 2 archive files at search time (1 local, 1 remote); 2 cache entries |
| Archives written | 3 runs (A1, A2, A3), each named on both targets |

Every form found was listed, and every listed, searchable copy was found. The output's `sample` shows three units: 6, 5 and 5 of 6 recorded forms found, with 11, 10 and 10 copies listed, each with two provider-held archive copies inaccessible.

### 3.3 Key versions at the end

| Version | State | Created | Retired | Destroyed |
| --- | --- | --- | --- | --- |
| 1 | retired | 1 | 410 | — |
| 2 | retired | 409 | 464 | — |
| 3 | abandoned (the aborted rotation's candidate) | 461 | — | 462 |
| 4 | destroyed (cut into no archive) | 463 | 466 | 467 |
| 5 | retired | 465 | 479 | — |
| 6 | live | 478 | — | — |

Versions 1, 2 and 5 remain retired, because each is represented in a provider-held remote archive. No exit from `provider_held` is implemented (F-I7-02).

## 4. Limits

These are copied from the result's `limits`, which every result of the reviewed script carries. Each one bounds what this pass shows.

- **Remote target.** rclone's `local` backend stands in for Google Drive, so no provider's retention, trash or versions are exercised.
- **Provider-held copies.** Replaced remote copies are listed but cannot be searched, because the provider may keep them. `none_missing_from_the_search` excludes these 420 copies, so it is not an unqualified completeness verdict under profile §6.
- **Search method.** The search looks for exact substrings: each recorded form's bytes, header and body, and each unit's `key_id`. It does not decode write-ahead-log records or pages.
- **No frozen snapshot.** A checkpoint precedes the search. Representations overwritten before the search are not shown to have existed.
- **File classes.** PostgreSQL's files are classed by pathname syntax only (F-I7S-03).
- **Concurrency.** Races between activation, abandonment and `complete_destructions` are argued from source, not executed.
- **Staging.** Only the writer's ordinary staging lifecycle is exercised. Crashed, relocated or uninspectable staging is covered in `tests/test_keys.py`, not here.
- **Destruction (F-I7-02).** Only a version cut into no archive is destroyed. Versions represented in a remote archive stay deferred.

This run also does not establish:
- a qualifying KMS or OpenBao (which the optional replica would use);
- per-unit erasure, purge or derived-key destruction;
- a rotation command or schedule;
- daemon wiring of `complete_destructions`;
- Gate 0.

## 5. Reading

**Material findings:** none new from the run. Open findings bearing on this evidence:
- **F-I7-02 (medium):** no exit from `provider_held`;
- **F-I7-01 (low):** an archive of a multi-tenant database carries only its own tenant's keys. The run has one tenant;
- **F-I7T-01:** repaired in the I-68 wording at `5182a48`.

**Realized results:** one run of the reviewed script, read in full above. Areas examined: every check, the inventory comparison, the key-version end state and the cleanup. The cluster was stopped, the committer closed and the work directory removed. Areas not examined are listed in §4. Materiality was judged against profile 0.60 §6 P-8 and D4 0.51 §§5.2, 14.5 and 15.

**Variants:** one run of one script revision. The script's earlier revisions were changed after review findings in three rounds; their smoke runs were development checks under the same parameters, not candidates for selection.

**Tensions:** none searched by the author beyond Astra's fourth-round search (its §8), which found no additional recorded D1 or D2 tension that changes the key-custody contract relied on here, and listed the deferred and open entries it did find. The author relies on that search; it is not the author's own.

## 6. For the owner

1. **Does this library-level P-8 run count as P-8's evidence for Gate 0?** It ran on `LocalKeyStore` with a local stand-in for Google Drive, and its completeness verdict excludes provider-held copies. D-174 does not transfer.
2. **F-I7-02.** Which exit from `provider_held` to build: retention-policy expiry under an applicable retention (D4 §14.5) or owner attestation. A related question is whether to establish an applicable Google Drive retention bound (profile §3.5).

Asserted by Claude (Opus 5.5), AI, Anthropic family. The author cannot accept this record; it is evidence for the owner's decision.
