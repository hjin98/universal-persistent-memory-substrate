# UPMS increment 16c · Boost P45R2 · Claude review

26 December 2026 · SSDP 7.2.1 · reviewer: Claude (Opus 5.6), a different model family from the author (Codex)

## PASS, with two medium findings to repair next

The high finding of the last review is repaired: a physical restore through a linked parent keeps the old instance. I found no way in which this piece loses data. Both medium findings hold deletions back too long; neither reports a deletion as finished too early.

## Findings

**F-RP45R2-01 · medium · A link left at the former place of the data directory holds every deletion.** `backup_work.custody`.
The settings now refuse a data directory that is a link, and tell the owner to name the directory itself. An owner who does that and leaves the link gets a second problem. The link's name is still in the older settings revisions, so each sweep opens it as a former data directory, without following links, and fails. The same happens to an owner who moves the data to another disk and leaves a link behind.
Shown: with the link in place a new deletion stays `purged_live`, `backup_work_data_directory <link> NotADirectoryError`. After the link was removed it became `complete`. The owner sees the path, but not that removing the link is the way out. By reading, the code before this piece did the same; the new refusal leads owners to it.
*Repair:* for a former name that is a link, check the restore folders beside it and the directory that it points to; skip that directory if it is already checked. Add a test.

**F-RP45R2-02 · medium · One row that always fails now stops all rows behind it.** `purge._retire`.
The place in the two page streams is now stored after the work of a page. Before, it was stored first. If a page raises an error, the next sweep starts at the same page again.
Shown with a planted error: six deletions, page size one, the second always fails, 20 sweeps. With this piece the first is `managed_complete` and the other five stay `purged_live`. In a copy without this piece the other five are `complete`. I know of no real row that fails for ever, so this is a lost safeguard, not an observed fault. An outage of the key service is caught and does not cause it.
*Repair:* store both cursors before the page's work, or in a `finally`.

**F-RP45R2-03 · low · The credentials' path is aligned in one direction only.** `config.parse`.
If `data_dir` is written with its real path and `service_dir` through a link to the same place, the restore takes the service credentials for a folder outside the instance (relative path `../../alias/data/credentials`), and `_preserve_service_files` returns without copying them. `upms init` writes both in one spelling, so only a settings file edited by hand can have this. It was so before.
*Repair:* resolve the parent of `owner_dir` and `service_dir` in the same way before the comparison.

**F-RP45R2-04 · low · A resolved parent with a space or an accent now stops the instance.** `config.parse`.
An owner may have used a link to avoid such a name. After the update every command refuses with `resolved data_dir has unsupported characters`. The message does not give the resolved path or a way out.
*Repair:* name the resolved path in the message.

## Answers

**a. The findings of the last review.**

| P45R | State | How I know |
| --- | --- | --- |
| 01 | repaired | the four cases run again with the real settings parser: the old instance is kept in all four, also after a later sweep. The registered mutant fails for the right reason |
| 02 | repaired | 40 deletions: all complete after 2 sweeps (before: 6). See finding 02 |
| 03 | repaired | parent of mode 0555: `complete`, nothing written; mutant fails |
| 04 | repaired | `complete`, empty list of backups; mutant fails |
| 05 | in part | refused clearly; see 01 |
| 06 | repaired | dead writer: folder gone before `managed_complete`; live writer: `purged_live`. The changed test itself needs Unix sockets and was only read |
| 07 | repaired | the module's test |

Resolved against unresolved paths: `keys.py`, `gateb_entry.py`, `replica_backup.py` and `restore_command.py` now use the one resolved path. Gate B checks both spellings. Claims of a crashed archive run that an older release stored with the link's spelling cost one failed archive run and then clear themselves; that was so before this piece. The remaining place is finding 03.

**b. A data directory that is a link.** The message names `data_dir` and the reason. Command line, daemon, MCP server and worker all read the settings first, so nothing is changed before the refusal (read, and tried with the parser). `upms init` refuses an existing link by itself. An existing installation with such a link does not start until the owner edits the settings; then finding 01 applies.

**c. The five seconds.** At a load of about 20, with 63 deletions and their keys: the longest key page took 0.09 s, the longest deletion page 0.05 s, the whole sweep 0.58 s. A producer waited 0.55 s. So a page alone does not take long. The clean-up before the pages has no bound: a very large folder could take longer than the ten seconds that a producer waits, and that producer is then refused. This was so before. If the clean-up alone uses up the five seconds, one page is still done, so the sweep moves on. Deletions behind the stop place are reached in the next minutes, except in the case of finding 02. While an archive is being built, the key stream starts from the beginning again; the report's sentence that each stream resumes is not true there. The effect is small.

**d. Removed targets.** Yes, a file can remain without a row. Shown: an unfinished archive of this instance at a removed target, without a row, stays there and the deletion becomes `complete`. The changed test asks for exactly this. In the product the row is written before the file, so I found no ordinary way to such a file. D4 §12.6 counts copies by their rows, so the behavior agrees with the text.

**e. The absent former directory.** Yes, an unplugged disk looks the same. If the folder, or its parent, is missing, the sweep skips it and the deletion can become `complete`, although the disk may hold the old instance. An empty mount point also counts as missing. The module's test `test_former_data_enoent_skips_only_the_data_directory` shows it with a renamed parent. A permission error still holds.

**f. The merge.** All product and test hunks of the piece are in the merged tree. Seven files have other hashes than in the author's table, because other pieces changed them too: `backup.py`, `deletion.py`, `purge.py`, `review_mutants.py`, `test_backup.py`, `test_increment16c5_round1.py`, `test_restore_assembly.py`. The sealing of P47B runs after the sweep, in its own commit. The configuration lock of P51 is not taken by the sweep. The modules of P45, P47 and P51 pass on the merged tree. I ran no test of P50 by name.

**General.** (1) See a. (2) New against the tree before: 02 only. The changed tests ask for less in one place: the BK11g test no longer checks each step before `purged_live`. That is acceptable, other tests cover the steps. (3) Four of the seven new mutants were run; each failed for the reason it names. The new budget test does not see finding 02. (4) The change is small and removes the many path calls. I name nothing more that must go.

**On the texts.** No SERIOUS CHALLENGE. The question in (e) belongs to Amendment 22. I relied on no D1 or D2 authority, so I made no search for tensions there.

## Not checked

This sandbox refuses Unix sockets. Not run, only read: the whole physical restore with a linked parent, BK11g, X12, the running daemon. For these there is only the author's report. Also not checked: real rclone, a real unplugged disk, power loss, Gate B adapters, long runs, and the other mutants.

Realized results that I produced, all on disposable clusters with synthetic text: the probes `scratch/r2_fs.py` and `scratch/r2_db.py`; `test_backup_work` with `test_p47` (78 tests, one skipped for sockets); `test_increment16c5_round1` (16, two skipped); `test_backup_p51` (11) and `test_backup_p51_policy` (10); 16 tests of `test_backup` chosen by name (staging, configuration, links, BK4). All passed. Two of my probe runs failed through my own errors and were repeated; one command also named a test module that does not exist; one timing run with 150 deletions never ended because of a wrong stop condition in the probe, and I replaced it with 64.

Variants: besides the merged tree, five. One copy without this piece, to see what is new (used for finding 02 and for the old claims in answer a), and four registered mutants, chosen for the holds that matter most. None was selected by its result.

## SHA-256

| File | SHA-256 |
| --- | --- |
| `scratch/P45R2.diff` | `7045fb75334b6ad5bf8a86ada77c3dac267cc20b5c345955d73c014b42fbb8a1` |
| `workplans/active/UPMS_Increment_16c_Boost_P45R2_Report_2026-12-26.md` | `88f11bb9e0f8c9f5a14943f089aa7d0c209654f039bab1f653e644410e8736cb` |
| `scratch/r2_fs.py` | `bb3ced3918c880330e01b4d45a8ace71daa11bb93759cf46f2a0bab34167a5fb` |
| `scratch/r2_db.py` | `3df8a121dc3dfe16258812730bbb323cffd2d2eab59b586ae227f0f1ebe013bb` |
| `src/upms/archive.py` | `11b9a3fad0a673ec31034fde44a6dc88ca212c4efcbc3b60cb5087dd02c1871a` |
| `src/upms/backup.py` | `f7c2af42ddfcc8feb7d1e1ea194e3fac544b3ac51c088d2d6b300cc2b873e4b0` |
| `src/upms/backup_work.py` | `e5f722c98d3518dd5b518751698f88e3990507f6aa915df3d89246e8f58ad3cc` |
| `src/upms/config.py` | `062fe6fec874c9580992db29bcbf8436f0f9391d2abd39b53cb962517b018bf4` |
| `src/upms/deletion.py` | `69535e494ff44190435734506f9982ca1e8ff074c3f152b973512f2cc994cb20` |
| `src/upms/gateb_entry.py` | `4a2cc6e3e46d08e5b33c5b699941a67fd102d5e55fa4643b72c72c1e915d5769` |
| `src/upms/keys.py` | `67c5317edff9511de1a4e5d33234ddebe71859dba102ea0b74a18c00de44465d` |
| `src/upms/purge.py` | `cfad24074a9363f7ef494f72a522ed29d12ada0954f5f4aaeed93a5b612fe39f` |
| `src/upms/replica_backup.py` | `f61a0fd5ad3b559482e9b2ecd3df94afecf49b6d1fc16b3c1f1f26c18d525525` |
| `src/upms/restore_command.py` | `b279f81c82676f8ae51f9e9de015ef28bd6703623f6f55a5f12570400fd29823` |
| `tests/review_mutants.py` | `4a2b3941282834c5361abb11365736fbfe2706fa95d3f0068c9d87ee2ee5195d` |
| `tests/test_backup.py` | `b210c954d51b22da133818aa24b51d08547328dcfae283ccd0f6aa6c45d304d0` |
| `tests/test_backup_work.py` | `18ca0c1a0413943308dcb32c1d0f8a0f0eeb33f190ca92fef87c6b771395bd11` |
| `tests/test_increment16c5_round1.py` | `670120d84ecc42ee585125a50e1a0e9a5b90471688e1d79816c78612418a0926` |
| `tests/test_restore_assembly.py` | `4d5da0e9f915771b981bb90fa1b56771aa24a29456cf2cc7e717f175e2c988d0` |
