# UPMS Gate 0 Probe P-1, Migration Step on the Five-Migration Schema, 22 November 2026

22 November 2026 · run and written by Claude (AI, Opus 5.5) under the owner's delegation (D-147) and the owner's instruction "Continue.", after Astra's second-round PASS of the revised probe for one bounded run · **evidence record, not authority**: it accepts nothing and passes no gate

**P-1's migration step passed on the current schema** (migrations 1 to 5). P-1 is defined by the ratified profile 0.60 §6 (`UPMS_Pilot_Profile_Binding_Candidate_0_60.md`, SHA-256 `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc`). Its pass condition reads: "Cluster starts; migrations apply; a crash (`kill -9`) after an acknowledged commit loses nothing."

This is the storage item (row 10) of the Gate 0 readiness assessment, revision 2 (`UPMS_Gate0_Readiness_Assessment_2026-11-22_Revision_2.md`, `4ad546a7111fc3482b85787f633169b944722a71ac130ce52585d71bb5c2567c`). Whether it, with the 6 November P-1 run and its limits, counts as Gate 0's storage evidence is the owner's decision (§5).

## 1. Setup

| Item | Value |
| --- | --- |
| Script | `probes/gate0/p1_migrations.py`, SHA-256 `9a6fefc64deac6ceb06ff5c7b5d156c03974a0fae5f7de7ac2b9236bfa5a133b`, the hash Astra found fit for one bounded run (`UPMS_Gate0_Readiness_And_P1_Migration_Probe_Repairs_Astra_Review.md`, `6d7f92a27168caa6cebeae425186c7cf48a94c08921e84dc5f12ccebfdb1ab98`, §6), at commit `ab8ba2c` |
| Code under test | `src/upms/db/migrate.py` and migrations 1 to 5 (digests in the result: `ab6b2c94…`, `8676c23a…`, `87bc314d…`, `d67bc5a0…`, `0e26b7f9…`), the committer and bootstrap, at commit `ab8ba2c` (unchanged since increment 7's PASS at `5182a48`) |
| Run | One run, 22 November 2026 08:42:22 to 08:45:18 UTC (2 min 56 s). It ran in a terminal tab the author opened in the owner's terminal, since the author's sandbox cannot create Unix-domain sockets: `ORT_DISABLE_TELEMETRY=1 .dev/env/bin/python -I probes/gate0/p1_migrations.py <abs>/.dev/env/bin <abs>/.dev/p1-work <abs>/.dev/p1s <abs>/src 10`, exit status 0. The work directory was removed afterwards |
| Cluster | PostgreSQL 16.15, psycopg 3.3.8; `data_checksums` on, `wal_level` replica, `synchronous_commit` on, `fsync` on, no TCP listener (`listen_addresses` empty); initdb 1.14 s, start 0.11 s |
| Output | `probes/gate0/results/p1_migrations_v5.json`, SHA-256 `785eb412400d14ac0b348baef630eeaa4b2f47075c294618aca23c438652e96f`, kept as printed. It names no local path. The 8 November result `p1_migrations.json` (one migration) is unchanged |
| Data | Synthetic only |

## 2. Observations

### 2.1 Verdicts

All nine held:
- `migrations_apply`;
- `clean_migration_equals_reference`;
- `reference_catalogs_distinct`;
- `interrupted_migrations_consistent`;
- `all_crash_rounds_valid`;
- `no_acknowledged_commit_lost`;
- `recovered_results_equal_acknowledged`;
- `positions_increase_in_ack_order`;
- `checksums_ok`.

### 2.2 Migration

**The clean migration** applied versions 1 to 5 in 0.92 s, and a second run applied nothing. Its projection equalled the reference for version 5. The reference projections were pairwise distinct: two forms at version 0 (an empty database, and one holding only the migration record) and one at each of versions 1 to 5.

**Interrupted migrations:** 10 rounds, each a postmaster `SIGKILL` while a child process ran the migrations.

| Recovered version | Rounds |
| --- | --- |
| 0 (no UPMS schema) | 6 |
| 1 | 2 |
| 3 | 1 |
| 4 | 1 |

**All 10 rounds recovered below version 5,** so in each the kill came before the last migration committed. In every round, after restart:
- exactly versions 1 to *k* were recorded as applied, with none unfinished;
- the selected projection equalled the reference for *k*;
- migrating again reached version 5 with the clean projection.

Every child exited nonzero. Kill times ranged from 0.21 s to 0.91 s.

The kills reached no round at version 2 or 5. The six rounds at version 0 do not show whether the child had begun migrating (`limits.interruption`).

### 2.3 Acknowledged commits under postmaster kills

There were 10 rounds. In each, a writer committed synthetic notes through the committer until the postmaster was killed.

| Quantity | Value |
| --- | --- |
| Acknowledged commits | 1,308 in all; 79 to 174 per round |
| Missing after recovery | 0 |
| Result reference, position or decrypted result different from the acknowledged one | 0 |
| Acknowledged event missing | 0 |
| Positions increasing in acknowledgement order | every round |
| Writer exit | server lost in every round (`AdminShutdown` 7, `OperationalError` 3) |
| Offline `pg_checksums --check` | 0 bad checksums over 24,480 blocks |

## 3. Limits

These are saved with the result (`limits`), with one addition from the review:
- **Kills.** The run used postmaster `SIGKILL` only: no power loss, operating-system crash or storage fault.
- **Kill points.** Kill times were drawn at random. Which versions they reached is recorded, not required; versions 2 and 5 were not reached here.
- **Catalog.** Equality is of a selected catalog projection and of table row counts, not of the databases. The following are not compared: roles, effective privileges through role membership, sequence and identity state, row contents, statistics and physical layout. The references are built by the same migrator under test.
- **Interruption.** A nonzero child exit does not show that a kill landed inside a migration transaction. Recovery below version 5 shows an incomplete migration sequence, not which transaction was reached.
- **Allocation.** No allocated volume or quota is exercised (profile §3.4: `upmsd`'s own disk admission).
- **Schema.** Empty databases only. A populated earlier-version database, including migration 5's backfill for existing scopes, is not migrated here.
- **Oracle.** The digest's power to tell states apart is checked only on the reference databases.
- **`child_error`.** It is the first field of the last line of the child's standard error. Astra's F-G0P1R-01 (low) shows it is not a reliable exception type. It decides no verdict, and here it reads `psycopg.OperationalError` in every round.

## 4. Reading

**Findings:** none new from the run. F-G0P1R-01 stays open (low) against the probe's reporting.

**Realized results:** one run of the reviewed script, read in full above. Areas examined: every verdict, every interrupted round and every crash round. Unexamined areas are those in §3. Materiality was judged against profile 0.60 §6's P-1 pass condition.

**Variants:** this is the only run at the reviewed hash. The development runs before review are listed in revision 2 of the readiness assessment, §5. None was selected as evidence.

**Tensions:** none relied on. P-1 rests on no D1 or D2 judgment.

## 5. For the owner

Together with the 6 November P-1 run (`UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md`), this run supports P-1's pass condition on the current schema:
- **The cluster starts.** It ran with checksums, synchronous commit and no network listener.
- **The migrations apply.** Interrupted migrations recover to a consistent version and complete.
- **Nothing acknowledged is lost.** No acknowledged commit was lost across ten postmaster kills.

Whether this counts as Gate 0's storage evidence, with §3's limits attached, is the owner's decision. The other decisions of the readiness assessment, revision 2, §3 are put to the owner with it.

Asserted by Claude (Opus 5.5), AI, Anthropic family. The author cannot accept this record.
