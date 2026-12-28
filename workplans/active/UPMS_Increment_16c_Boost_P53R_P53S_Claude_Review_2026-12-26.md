# P53R with P53S · Review of the repairs to archive custody

26 December 2026 · SSDP 7.2.1 · reviewer Claude (Opus 5.6), other model family than the builder · merged state F111

## Verdict: NO-PASS, one must

Five of the six points of the first review that asked for a repair are repaired. The answers of the new code are right:
no copy that holds content was missed in 3,451 random stores. The must is the cost (-03). It is bounded only for
stores in which no destroyed key was ever covered by an archive. In a store with ordinary archives it still grows with
destroyed keys times later archives.

## Findings

### F-RP53R-01 · must · the retirement search still costs keys × later archives

**Place.** `src/upms/keys.py`, `_RETIRE_STATES`, the inner `EXISTS` over `backup_inventory b`; index
`archive_write_positions` in `0047_archive_custody.sql`.

**What happens.** The screen joins all cuts ever recorded and asks (a) does a cut of the group overlap the unit's window
and (b) is the newest write of the group later than the key's last check. In ordinary life both are true for each
destroyed key: an archive held the unit and left, the key was destroyed, and one more archive was written later. The two
facts come from two different archives, so nothing is due, the check position does not move, and the exact probe reads
every later archive again for this key, in each sweep. No inventory row is ever deleted, so this only grows.

**To see it.** Real path (four units, one archive that covers them and leaves, keys destroyed by `_retire()`, then later
archives): 12 calls of `archive_covers` with 1 later archive, 48 with 10, 128 with 30, which is 4 × archives + 8, with
0 rows due. Time of one page read on synthetic rows, shared host:

| Destroyed keys, later archives | only late cuts (the report's fixture) | with older archives that left | trial repair |
| --- | ---: | ---: | ---: |
| 5,000, 100 | 0.095 s | 2.1 s | not run |
| 10,000, 300 | (report: 0.224 s) | 11.1 s | not run |
| 5,000, 1,000 | 0.148 s | 18.9 s | 0.134 s |

The first read of a sweep is always made, whatever its 5 s budget, and the sweep holds out backup and restore. The new
test `test_late_archives_do_not_repeat_unit_windows` has late cuts only, so it cannot see this.

**Shortest repair.** Let the probe read by cut, not by write position. Index `(tenant_id, lower(covered_positions),
commit_position)` with the same `WHERE`, in place of `archive_write_positions`. After the screen, a key is due if one holds:
1. the group is not the current one and `(lower(u.units) > h.restored) IS NOT TRUE` (no probe needed, the screen is exact);
2. a newer write has its cut in the window: `lower(b.covered_positions) >= coalesce(lower(u.units), 0) AND
   lower(b.covered_positions) < coalesce(upper(u.units), 9223372036854775807)`, with the present `archive_covers` kept;
3. `lower_inf(w.cuts)` and a newer write without a cut exists.

I ran this form: same answers as the plain comparison on 980 random stores, and the time in the table. The migration's
digest and the recorded schema must then be renewed. The count test needs one older archive that covers the unit and has left.

### F-RP53R-02 · limit · finished deletions reopen after a restore, and after the upgrade of a restored store

A foreign cut counts for each unit older than the restore, and so does an unmarked one, which is every archive from before schema 47. A deletion
recorded `complete` is then shown as `purged_live` until those archives leave, and afterwards as `managed_complete` until the owner answers for that
deletion. This is the safe side and it ends. It is wider than needed: a cut of the direct parent history at or below `restore_record.backup_position`
lies on the common part of both histories and can be compared by position. While such a copy may exist, each of these destroyed keys is judged again
in every sweep (about 3 ms a key with 100 archives, 20 ms with 1,000).

### F-RP53R-03 · limit · no test sees a wrong screen

Two faults of mine survive all 13 tests of `test_archive_custody`: foreign cuts put into the current group
(`_ARCHIVE_BRANCH` gives `h.history`), and staging left out of `unit_destruction_states`. The first is the worst kind: a
destroyed key is reported `destroyed` while a copy that counts exists. My random comparison catches the first. One case is enough:
a foreign cut outside the window of a finished old unit must show `destroy_pending` and be due; the same with a staged archive.
None of the nine new faults plants a break of the -02 or -05 repair either, though tests catch both (checked, below).

### F-RP53R-04 · wish · a product branch that only fixtures reach

`ArchiveCopy.prepare` drops the witness when the newest step is 44. No product path writes an archive on that schema, and the
fixture of `test_upgrade_source`, which the image tests share, already strips the witness itself. Without the branch
`StartingCutCase` (14) and the image module's log reader test pass. The three lines can go.

## Answers

**1. The earlier findings.**

| Finding | State |
| --- | --- |
| -01 recorded schema | Repaired. `test_upgrade_one_transaction` passes whole (35), with `RecordedSchema`. |
| -02 missing key row | Repaired, neither wider nor narrower. No copy slips past: without a record the lower bound stays open, so each foreign and each unmarked cut counts after a restore, and in the current history only cuts from the first proved purge on are left out. At that point the content is gone from the live stores. |
| -03 cost | Copy listing and status repaired (0.02 to 0.04 s and 0.04 to 0.08 s for 1,000 units, all shapes). Retirement search: F-RP53R-01. |
| -04 old shapes | Repaired. |
| -05 units after a restore | Repaired. An unmarked cut still counts if it lies in the window, which is right, because it can be of the current history. |
| -06 lost history | Repaired, three faults and a real build. -07 stays open as a limit, -08 and -09 as reported. |

**2. Same answer as the plain comparison?** Yes. I simulated whole lives of small stores (create, delete, late removal of the wrap, cut, late
publication, exit, key check, restore from any archive with replay, unmarked and unknown cuts, staged archives) and remembered what each archive
really holds. In 3,451 stores (2,313 with a restore) and about 12,900 deletions the listing, the staging, the holds per key, the shown key state and
the due keys were equal to a comparison written separately, and every copy that really held a unit was counted. Copies counted without need were only
foreign, unmarked or without a cut. The model has power: with more restores it catches a comparison by position alone (a held copy is missed) and a
wrong group in the screen. My first, milder setting missed the second, so I count the harder runs (1,987 stores) most.

**3. Cost.** Not bounded in ordinary stores, see F-RP53R-01. A group that holds a possible match on every key is not the bad
case: the page stops at 64 due keys (0.005 s) and judging them takes 0.2 s with 100 archives and 1.2 s with 1,000.

**4. Old shapes.** Source stage (schema 44, 10 tests), `test_upgrade_source` (18), and the schema-40 fixture pass. The step 46 → 47 gives old rows
`may_have_written = true` and no history, which is the safe reading. The older log entry of a publication on schema 44 lacks size and digest. It still
proves what it must: the writer compares the transferred file with both before it records `current`, the image check loads and verifies the archive
itself, and later cleanup without a witness asks for the archive's signed identity instead. The whole image round trip I could not run (below).

**5. Planted faults.** All 19 have one valid anchor and plant what their names say (read; not run again, the builder's logs
exist). `c14a_r1_archive_stops_at_retirement` has a second edit, needed because the window now comes from SQL.

**6. The lead's merge.** Right. `_changes` skips a complete deletion; without this, a deletion that the owner completes
between the page and its write could go back to `managed_complete`, because `copy_state` no longer returns early.
`upgrade_child.earlier_columns` removes only the default values, and another value or column order shows as a difference.

**Less code.** With the repair above the screen needs only the newest write and "has a cut without a position" per group; the joined cuts can go from
`_RETIRE_CUSTODY`. `_retirement_ready` asks the same questions in two ways; if `retirement_plan` and `destroy_retired` also pass `shared`, the other
way can go. `inventory_copies` repeats the query of `_archive_copies_holding`.

## What I ran, and what I did not

Runs in this copy: `test_archive_custody` 13 passed, `test_upgrade_one_transaction` 35, `test_upgrade_source` 18, `test_restore.SourceVersionStage`
10, `test_upgrade_image` 21 of 46 passed; the other 25 stop when the product starts its own server, which needs a Unix socket, and this sandbox
refuses those. Anchor check: 3,717, none invalid. Five faults of my own: three caught (end without a key row, unmarked cut ignored for a new unit,
foreign cut counted for a new unit), two survived (F-RP53R-03). Cost and random stores are synthetic rows in a rolled-back transaction.

Not checked: the schema-44 image round trip on this state (the builder reports 46 passed); the rest of `test_restore`, `test_deletion`, `test_keys`,
`test_archive_ops`, `test_replica` and the 8b module on this state (the builder's results are quoted, not repeated); physical copies in the random
stores; real targets, power loss, a store of real size. No product or test file was changed. Judgment rests on D4 §§5.2, 5.4, 12.6, 14.2 and core
§12.7; D1 and D2 were not relied on.

## SHA-256

| File | SHA-256 |
| --- | --- |
| `scratch/P53RS-product.diff` | `59846e71f8ba8027746e15da3bc7874deb3b2e5ea6bd6f3c243655b8efbee7f5` |
| `scratch/P53RS-tests.diff` | `7cbf9be2b841cd9d352b425b76d3b84c51ddbc682bae2df7c0864389afed4450` |
| `workplans/active/UPMS_Increment_16c_Boost_P53R_Report_2026-12-26.md` | `8158e4a4180e85f9515d48e1226930ca8f6f224be45e5d91d2cb303ae0018c55` |
| `workplans/active/UPMS_Increment_16c_Boost_P53S_Report_2026-12-26.md` | `248f4323c1a39c1799abe081823441974ba2ad1d0674a812f93e19b434f71164` |
| `workplans/active/UPMS_Increment_16c_Boost_P53_Report_2026-12-26.md` | `f1bcb105bf84bc53db8ec0001a019cf9f20a9c31e0e486be40699edb264a684f` |
| `workplans/active/UPMS_Increment_16c_Boost_P53_Claude_Review_2026-12-26.md` | `81be1db0eb1da7cee1fa3422ada2e6df2fbf4b4afe8e4246663742f066be3a6e` |
| `src/upms/README.md` | `b59af0b02b0b5d1cae3969af1b97269ef8a3d758eb0512edced2bbf5c06fca4d` |
| `src/upms/archive.py` | `d258b60385a5366f1c594c5e17f5355106dabd985f015344152b941fcea601c5` |
| `src/upms/backup.py` | `4ff020b25dd1ff6de5fd0ca04a179603d231893a690ac73d295d38c938915bcd` |
| `src/upms/db/migrate.py` | `516a4b14d72c77c4bf2c16b13bdde51cb2867dc3fbce67c551922e2d9053bcb8` |
| `src/upms/db/migrations/0047_archive_custody.sql` | `ccf180d17be7f6a45fa017d49c2e3428c0932c30c55b2da099826f46e3b011a5` |
| `src/upms/db/recorded_schema.json` | `f9d2237c36063021c5bd8a91eb9b2583a7b089ecb83adee97b999ac9f33ef56c` |
| `src/upms/deletion.py` | `09d912737be603ea52bbb5ce00feeaa383da600aa1e9ee2805b51632ff0f63bf` |
| `src/upms/keys.py` | `1dba7a3a303c30f23ceea2ea323fa6e82d0c73ee509d1feab0f1b612480db0f1` |
| `src/upms/purge.py` | `6aa81b918a911fa5b2122c05cda273bfb5f72e0323dd0ebe794067c07ed3a45d` |
| `src/upms/restore.py` | `dcbec69a02702cd070a8475418c795c13381127b9149fd3321339d17f383bb0d` |
| `tests/review_mutants.py` | `165aafc547463ef78a60d1a6113a28d880b4ffc58598b6ab8d36b38b9d110921` |
| `tests/test_archive_custody.py` | `b1919c5f39b4c1c614c60e96d98e7b687cece4276015cd1cc61a93ff799ebeea` |
| `tests/test_increment16c5_round1.py` | `748d5f464252ac10a9fc40bbb578a1e8e66893bac1e746469c46b3b59b2f454e` |
| `tests/test_keys.py` | `d1760ecb7d20a955eefcfd7a4f2549d4dd007fcee943bfb45390b8320fac728d` |
| `tests/test_replica.py` | `fa333ee9fa082d6081312b63a470a9230db24b6f0709064848601714dda7d9a6` |
| `tests/test_restore.py` | `d22cc4813b2c1382bc7d15ec14b96c3c633efe24719d1a3ec0828b5ac25a0c8c` |
| `tests/test_upgrade_matrix_db.py` | `fb71cca21e913f0140172a8ea86c3683b83fdf41a64ac83393bb30b424a618de` |
| `tests/test_upgrade_one_transaction.py` | `80e503dcae82f40d1e9dcf0e9292a394d28698771c24846e3398d910d500e3da` |
| `tests/test_upgrade_serving.py` | `638227d2909fefe061e6471d4219e72283133644e1f1a1828951251379638929` |
| `tests/upgrade_child.py` | `6843b063537f373f5e4c6ed7d4dec1df9bf1bc457bc2c53992733d865d555f06` |
