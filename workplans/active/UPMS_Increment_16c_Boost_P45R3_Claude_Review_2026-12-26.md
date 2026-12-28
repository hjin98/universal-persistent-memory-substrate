# UPMS increment 16c · Boost P45R3 · Claude review

26 December 2026 · SSDP 7.2.1 · reviewer: Claude (Opus 5.6), a different model family from the author (Codex)

## NO-PASS: one new medium fault with a short repair; the four old findings are repaired

**F-RP45R3-01 · medium · new · During an outage the row-by-row retry keeps backups and restores out.** `purge._settle_page`.
If a page fails, every row is tried alone, whatever the error was. The five seconds are checked only after the page. If the cause affects every write, for example an online replica that does not answer, up to 64 keys and 16 deletions fail one after the other while the sweep holds its lock. Waiting for the replica has a limit of 2 seconds per write, so a full page can take about 160 seconds (calculated), and this can repeat each minute. A producer waits only ten seconds.
Shown with a planted failure of 0.4 s per write and 12 deletions: 38 attempts, 15.4 s, and the waiting producer was refused with `backup_work_purge`. In a copy without this piece: one attempt, 0.5 s, and the producer got in after 0.3 s. No deletion was completed wrongly, and all completed after the outage.
*Repair:* try rows alone only while the five seconds last, and do not split a page for an outage (`replica_unavailable`, lost database connection): end the sweep as before. The cursors are already past the page, so nothing is held for ever. Add a test in which every write fails.

**F-RP45R3-02 · low · The message for a link to the present data directory can mislead.** `backup_work._former_work`. This is the usual case after F-RP45R-05. The owner is told to check the target "for copies and account for them", but the target is the live instance. *Repair:* if the link leads to the present data directory, say so, and that only the link is to be removed.

**F-RP45R3-03 · low · The log does not say which row failed.** `custody_completion_retry kind=RuntimeError` names no deletion; the 24 failed keys gave 24 equal lines. *Repair:* pass the identity, as `scheduled_deletion_retry` does.

## Answers

**a.** Repaired. In both cases (link to the present directory, link to another one) the deletion waits, the owner sees the path and the action in the deletion's status, and it completes after the link is gone. The link and its target are left alone. This fits D4 §12.6: the sweep claims nothing about a place that it cannot prove. Completion after the removal rests on the owner's word, which is not recorded; that belongs to Amendment 22. The command is safe: `unlink` removes only the link, the path is absolute, so a leading dash does no harm, and spaces and quotes are quoted correctly. A control character is kept as it is; if a display escapes it, the copied command finds no file. The status shows the text to the owner at direct entry only.
**b.** Repaired for one bad row: with pages of 1, 3 and 16 the other five deletions became `complete`. A row alone passes the same checks under the same lock, so I found no way to complete what the batch would have held. For the time, see 01.
**c.** Repaired. All four spellings of `data_dir` and `service_dir` now count as inside the instance, and the message for an unsupported name gives the resolved path. Gate B gets the original spellings too, and the restore's work settings drop them (read, and the module's test). The four restore cases of F-RP45R-01 still keep the old instance.

**On the texts.** No SERIOUS CHALLENGE. I relied on no D1 or D2 authority and made no search for tensions.

**Not checked.** Everything that needs Unix sockets (whole restore, BK11g, X12, running daemon), a real replica outage, Gate B adapters, the author's mutants, other modules.

**Realized results that I produced,** on disposable clusters with synthetic text: `scratch/rp45r2/r2_fs.py` again; `scratch/r3_db.py`, which replaces the old database script because two of its helper files are not in this tree; 15 chosen tests of `test_backup_work`, all passed. The first run of `r3_db.py` ended at its time limit, and its first deletion was a delayed one through my own mistake; I corrected both and repeated those parts. Variants: besides the merged tree one, a copy without this piece, to see whether 01 is new. All seven changed files have the hashes of the author's table.

SHA-256: `scratch/P45R3.diff` `5facd0f3e6efefe7caaf1d05a746a48e59d6033a04fd918b98b4640126cdd477`; `workplans/active/UPMS_Increment_16c_Boost_P45R3_Report_2026-12-26.md` `25df46443803bdfd5bb2bdd1caa01a37c8919ce1b5cbc9b81aed45805643a95d`; `src/upms/purge.py` `1754183b9f8c921e7ca7b4cf921a63c979d6710184604ea20d165fd9eb1e0014`; `src/upms/backup_work.py` `658ec51aab8a9930d8d5abbb6cd3465f9589d57bd1dfc09a7031d780f771acce`; `scratch/r3_db.py` `593c0ac18e15d92eab4fc69a84e24e46caa8955e5f542e6fbe31d2ff37ab104d`.
