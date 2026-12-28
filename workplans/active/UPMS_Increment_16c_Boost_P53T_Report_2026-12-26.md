# P53T · Bounded retirement search

26 December 2026 · SSDP 7.2.1 · F118. Review SHA-256 `c03c3142d0d3ccae85e74f4234afde4900b6a8e55faa8ce3519b0b4a7389c685`.

**F-RP53R-01.** An old overlapping cut and a newer write could satisfy the two halves of the screen on different rows. With no due key the check position stayed put, so the next sweep repeated the search. The index now starts with tenant and cut. The newest unknown cut and the newest other-history write settle their conservative cases directly. The remaining probe reads newer writes inside the unit's half-open positional window. Regenerated the recorded schema and renewed migration 47's digest.

**F-RP53R-02.** The extra outside-copy question remains a limit. Distinguishing an archive on the shared parent prefix safely needs authenticated parent provenance and consistent changes to listing, completion and key custody. A local comparison with the restore position does not establish that provenance. An older finished deletion can still show `purged_live`, then `managed_complete` until the owner answers. Lost targets and per-copy explanations remain open.

**F-RP53R-03/04.** An old unit's out-of-window foreign cut now has separate assertions for displayed key custody and sweep eligibility. A staged copy holds the displayed key state on its own. Shared retirement inputs and archive-row reads replace duplicate queries. Removed the schema-44 publication branch from the product. The predecessor fixture already supplies its original log shape. Product code is 10 lines smaller than F118.

| 5,000 keys, later archives | F118 page | P53T page |
| ---: | ---: | ---: |
| 100 | 1.733 s | 0.083 s |
| 1,000 | 16.309 s | 0.089 s |

The count witness retains an older inventory row for an archive that held the unit and has left. Nine added late cuts caused 18 extra comparisons on F118 and exceeded the bound of nine. P53T passed. Timings use the review's disposable fixture with 500 older cuts. F118 filtered 100 or 1,000 archive rows in each of 5,000 probes. Both P53T index plans put both cut bounds and the write position in `Index Cond` and returned zero rows from the exact probe.

**Random comparison.** With seed 53047, the plain comparison agreed on 2,489 synthetic stores, including 2,304 restored stores, 12,284 deletions and 10,406 key eligibility checks. The probe compared copy and staging listings, displayed key state and the retirement page. Every modeled actual hold was counted.

**Runs.** Whole `test_archive_custody` 13, `test_keys` 26, `test_archive_ops` 41, `test_migrate` 17, `test_upgrade_one_transaction` 35, `test_upgrade_source` 18 and `test_restore` 59 passed. `test_deletion` ran 71 with only the known `test_p42r_the_status_shows_what_the_mirror_task_saw_last_and_when` failure. Five targeted controls passed: replica retirement, bounded archive lookups, the schema-44 private image log round trip, ENC-1(g) inventory and retirement held by payload repair. No sandbox socket refusal occurred.

**Mutants.** Four new faults failed at their intended assertions: `p53t_compare_every_late_cut` (27 extra comparisons), `p53t_foreign_screened_as_current` (wrong shown state), `p53t_foreign_rechecks_skipped` (missing due key) and `p53t_states_without_staging` (missing staging hold). Six reanchored faults also failed at their assertions: `c7_interval_unbounded`, `c14a_key_archive_ignored`, `c14a_r1_archive_stops_at_retirement`, `s1_enc1_retired_key_archive_unlisted`, `s1_enc1_retired_key_destroyed_early` and `p45_retire_while_held`. The final check found zero invalid anchors in 3,794 definitions.

**Evidence and variants.** I inspected Claude's findings and per-history trial, and reproduced the count failure and F118 plans. I ran 12 source variants: F118, its P53T descendant using a single summary, and ten single-fault descendants of P53T chosen for the review findings or moved anchors. I produced and read disposable PostgreSQL, filesystem, schema, timing and mutation results. No agents were used. The null envelope covers the exercised synthetic stores, local targets and predecessor fixtures. It excludes production stores, real providers, power loss, deployment and full suite qualification.

**Recorded tensions.** I searched D1 1.22 F-53 and D-65, D-209's F-46.3 reading, semantic history and local reviews for deletion and restore coverage, and SC-D205-R3-01, F-D207-R3-01 and F621-01 for retrieval and resource evidence. The records cover exact target binding, disclosed restore gaps, waiting spans, comparative-study and wording dispositions, and T148/T167 resource qualification. None changes archive custody. D2 1.18 and the D-208 package themselves, private discussions and other off-export records were outside reach. The repair follows D4 §§5.2, 5.4, 12.6, 14.2 and 14.5 and the review's reading of core §12.7.

| Changed file | SHA-256 |
| --- | --- |
| `src/upms/backup.py` | `1df8fb19039c8290a87cff5a0aa3ef66d094d5b31d6bc7dd490e7239524dd3e3` |
| `src/upms/keys.py` | `f72d4af116f2b22d5f2ae4d1da1149ac44d2e827c7c28be1498e4d1762f525c8` |
| `src/upms/db/migrate.py` | `85e053f569dc38b0c3d2a95b185426288e28aede9647195c68dc62a16c75b8d4` |
| `src/upms/db/migrations/0047_archive_custody.sql` | `bd4531fc872c3b511acf63e59c67ce571072b879c522a440352934419ad3e85a` |
| `src/upms/db/recorded_schema.json` | `896c87e21b0d536a7253dd5d334308499c2662e69d01605852df264c1a6ec347` |
| `tests/review_mutants.py` | `01b3b9ed6178ddaa3259415d14345e5d793afe9bfc7e3de6f19a9bf459487398` |
| `tests/test_archive_custody.py` | `414aaab958fe17d8853a12b44840f3bdf68fdfa0559cb24df65041e8d66c6299` |
| `tests/test_increment16c5_round1.py` | `170c286801ed3038c8468f322f2bed6397043dedc7d209f44f169fcfe0e2b6d0` |
| `tests/test_replica.py` | `87579dd895c8cc1bc8d2ea691583705e8f06cff6d612286170e92e9917293bc3` |
