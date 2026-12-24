# Increment 16c: review of the repair of the archive command (F-S1-05)

24 December 2026 · SSDP 7.2.1 · D4 · Reviewer Claude (AI, Opus 5.6); author GPT-6.2 Sol. **PASS for merging. This accepts nothing; acceptance is the owner's.**

**Limit of independence.** The reviewer proposed the way (acknowledge the file, keep nothing) in the brief. The author was asked to check it and to choose otherwise if it was wrong. The review is by another model family than the author, but it is not free of the reviewer's own idea.

## Subject

`src/upms/replica_backup.py`, SHA-256 after the repair `3d76b40e69dfd75f65f9b292ff1ce10af550adc7d0d034cf1264a49f38596479`; I-164 in `src/upms/README.md`; one test and three mutants. Report: `UPMS_Increment_16c_Archive_History_File_Repair_Report_2026-12-24.md`.

## What was checked

| Question | Answer |
| --- | --- |
| Is the accepted name PostgreSQL's? | Yes. The installed PostgreSQL 16 header writes backup history names as `%08X%08X%08X.%08X.backup`. The pattern is exactly that, matched as a whole |
| Is anything lost for a restore? | No. The file is information about a base backup. Recovery reads the `backup_label` inside the base, and UPMS requires every complete segment of a cut before it publishes it |
| Is anything claimed that is not archived? | No. Nothing is stored, no inventory row is written, and segments take the same path as before |
| Are other names still refused? | Yes: timeline history, partial segments, wrong case, wrong length, a trailing line end, a path |
| Does the real path work now? | Yes. The real-time test of V-16 passes with real sockets on this code; it was red without it |

## Findings of the author, and my reading

- **F-S5-02 (timeline history and partial segments).** They are still refused and would stop the archive if PostgreSQL offered them. It offers them only for a timeline switch with archiving on, and the product promotes with archiving off. No present text asks for more. Open for the next revision of D4 §14.3.
- **F-S5-03 (a stuck archive is hard to see).** PostgreSQL shows the failures in its log and in `pg_stat_archiver`; UPMS's own status can stay silent. This defect lay hidden for the same reason. No present text asks for a status field. **Proposed for the next revision of D4 §14.5:** the backup status should report the age of the oldest segment that waits for the archive.
- **F-S5-04 (the test stopped early).** Met: `UPMS_V16_FULL_WINDOW=1` keeps the worker running through the final deadline.

## Statements

No material finding against the repair. No agents were used. I read the change, its tests and the PostgreSQL header, and looked at the logs of the real-time test; I did not examine other hosts, load, an off-site target or a promotion. One product variant was reviewed, on one line. No judgment here relies on D1 or D2.
