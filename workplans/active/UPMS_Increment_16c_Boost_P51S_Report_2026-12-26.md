# P51S · Amendment 19 backup observation

26 December 2026 · SSDP 7.2.1 · Codex, implementer · F89 → P51S · independent review pending

**SERIOUS CHALLENGE · D4 owner decision pending.** A two-minute observation and a metadata match against an earlier full read do not meet a strictly contemporaneous reading of Amendment 19 §14.5. The agent request cannot wait for a provider under D4 §11.1. P51S provisionally needs these sentences in Amendment 23.

1. “A protection statement may count a proved publication with no recorded exit based on a target listing at most two minutes old. At listing time, its metadata must match a full verification at most 24 hours old. A published file is read in full at publication. Observation evidence is rebuilt after restart.”
2. “Evaluate each copy separately. Keep the files already verified when a target window ends. A missing name stops counting when a completed listing omits it or the earlier observation expires. An uncheckable name contributes no protection.”
3. “Show the time of the observation, using ‘last tried’ for an unsuccessful check. Only loss rows supported by a file found carry that time in their loss text. When verification is incomplete and no usable off-machine or declared copy is found, report unknown loss for applicable targets. Retention, upgrade and restore require their own checks.”

Amendment 19’s phrase “for that statement,” the three cases or warnings in core §12.7, T178 and D4 §14.5, and BK-6’s warning and absence cases need the corresponding wording.

## Repairs and limits

- **01.** Due publication goes first. Refusal, its waiting period and a failed outcome allow independently backed-off retention. The existing scheduled-refusal classifications are preserved.
- **02–03.** One listing per target feeds a 30-second read-only worker window. A bad copy is named while verified copies still count. A timed-out read leaves completed work in place and later checks try the least recently attempted names first. New remote publications stream the final bytes even when the provider offers a digest. The first background verification establishes a stamp, including after restart. Later matching stamps avoid full reads for up to 24 hours. An archive too large for a full read in the window cannot establish background credit through that read. The window bounds worker transfers, with setup and teardown outside that bound.
- **04–07.** Owner status reads attempts, proved publication history and retention records fresh. Recorded exits also remove cached presence from serving views. The worker wakes after a run and fails independently of the scheduler. A failed check says “last tried.” The three existing loss assertions are unchanged. The fixture helper leaves the observation empty when there are no targets.

Local stamps compare size, device, inode, mtime and ctime. A content change with the same metadata, including filesystem corruption that updates no metadata, can escape the listing. Provider stamps use size, modification time and object ID when supplied. A provider-side replacement can preserve those fields. The 24-hour limit applies at listing time. A statement may therefore rest on a full read up to 24 hours and two minutes old. No durable state was added. Product Python grew 104 net lines, above the approximate 80-line target. The new observation lifecycle and the bounded history projection account for most of the increase. `backup_work.py` was left untouched.

## Evidence and scope

- F89 failed five direct probes in `p51s-baseline.txt` and two in `p51s-baseline-more.txt`. `p51s-baseline-time.txt` isolated the surplus loss timestamp. The review independently measured the single-window starvation and established F89’s prompt agent page. Input review SHA-256 `1e41871189026f270a04e4796cc7c9ea62d0768ab6fdc348e0fd21d79d990dd5`.
- `p51s-controls-final.txt` passed 56 test executions, including the three original assertions, T175/T177 and the protection paths. `p51s-disk-stamp.txt` passed two further probes. The first reserve refusal reduced the retained files from four to one. The earlier 138-test backup run in `p51s-backup.txt` had two failures, both rerun successfully in the final controls after updating the publication expectation and fixing checked absence.
- `p51s-mutants-policy.txt` and `p51s-mutants-integration.txt` recorded 20/20 intended kills (14 new and six inherited). `p51s-anchors.txt` checked 3,497 definitions with zero invalid anchors.
- I produced, ran and reviewed synthetic fixtures and fault injections. Material findings are above. No agents were used. I evaluated two product variants, F89 and P51S derived from F89, plus 20 single-fault P51S variants. The null envelope excludes the real owner tool, production data, genuine remote providers, multi-host operation, power loss, production-sized archives and the full suite. PostgreSQL used TCP. The worker’s Unix socketpair ran in the fixture.
- I searched the accepted D1 1.22 P2, P11, F-34 and the recorded D-65 restore-coverage lineage for changes to attribution or known loss. I checked D2 1.18 §§11–13, including its pilot latency envelope. I found the D4 timing conflict above and no further D1 or D2 conflict. Branch-only D-230 and Amendment 23 texts and real pilot measurements were outside the reachable record.

## Changed files · SHA-256

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `0d02001897bfe88b1099522092d966f7fcbaa268a9dbd3bcff98c8d548d811db` |
| `src/upms/archive_ops.py` | `140b574f3e3379670b22cb6970083f90249dbd79aa05dc166c7a6717daead14d` |
| `src/upms/backup.py` | `b4b10b566af8da027f183c62936e175ae8afed01f350073bea9219df101a5087` |
| `src/upms/backup_worker.py` | `28c7285b0d3dda0cde63b87c68646e1b6e935c9454add9ed532a99c6e7190c3b` |
| `src/upms/daemon.py` | `63de68317881b7bfb5bee13a721fcdb3f46ccec58c575c6afc6d115365d311d7` |
| `tests/review_mutants.py` | `b88c2797144fa7a39849338dba52c300d259620dcb1c1e1ef479990184f2b155` |
| `tests/test_archive_ops.py` | `83c0a20d8351dac4c88005588a36d9cb8a91fd9a1badf4a0a028416866f6422c` |
| `tests/test_backup.py` | `819dcc1b8b4f966af950797c67952e9efdfecc05eb7d3870687e6ee128feffe9` |
| `tests/test_backup_p51_policy.py` | `c32ed16b350812f06ebc2eca9056abb8faf0c611bd0821897208abe805df0018` |
| `tests/test_backup_p51r.py` | `6b959386a6bdc5eb339b4d73b7e7819760a1eda8c115b0d0c884b63eb7dd4fc6` |
| `tests/test_backup_p51s.py` | `2553ad7db550e44ebd1c1e56a25c65eddbee241b8a956f4ccb1043f86293a332` |
