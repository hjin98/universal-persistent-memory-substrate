# UPMS increment 16c · Boost P45R

26 December 2026 · SSDP 7.2.1 · Codex implementation candidate for Claude review

P45R repairs F-A19-58 at the deletion-completion commit for the listed work areas of this installation. The sweep checks durable absence and keeps its writer fence through the completion and key-retirement commits. It also rechecks the configuration generation at commit. D4 0.85 and evidence 1.89 match D-209. Amendments 1–10, 12–17, 19 and 20 govern as ratified, including D-226 through D-231. The work is limited to the custody repair, with existing deletion states, inventory schema and exit bases.

The F76 product source digest is `1b55e278f873fe992acc886f28a94fdaa480e4251ecb36990deb62849dfaef07`. The input review `UPMS_Increment_16c_Boost_P45_Claude_Review_2026-12-26.md` has SHA-256 `cffd6659f244d9bb0343fa63e7f9c77bd88f048c9f9a3c8ecc23dcd44cbbb0ee`.

## Judgment and changes

| Finding | Judgment and repair |
| --- | --- |
| 01 | Agree. A shared producer waits up to ten seconds for the exclusive sweep. The scheduled purge limits custody scans to once per minute. The sweep enters outside the commit lock and never waits for a work lock. Deletion status projects the recorded observation without acquiring a work lock. |
| 02 | Agree on the retained admission lock. Removed it, the guard bypass and the secondary restore work lock. The archive confirmation displays a verified cut, so its staged source keeps its shared lease through the prompt. Other producers can enter during the prompt. The archive writer and restore cutover retain their own operation-specific serialization. |
| 03 | Agree. Private, service-owned work roots admit cleanup by reserved name, owner, mode and mount. Prepared siblings carry an inode- and instance-bound mark before rename. Legacy marks tolerate a device renumber. An unproved legacy sibling can remain while another restore starts and still holds deletion. Reserved private WAL temporaries can be retried after a pre-mark kill. |
| 04 | Agree for dead and reused PIDs and normal PostgreSQL files. Kept the pidfd check for a live postmaster and the refusal on malformed stop evidence. Removed the recursive member-name whitelist once directory ownership is proved. |
| 05 | Agree. Only an absent former data root is skipped. Its reachable parent is still checked for sibling work. Permission errors retain the hold. BK4 is unchanged. |
| 06 | Agree on lost local targets. An absent local target holds through inventory. A reachable target with ambiguous material still holds until that material leaves. Other locator errors remain custody uncertainty. Restored the D4 §§12.6 and 15 attestation and key check in BK5 while the target remains absent. |
| 07 | Agree. The archived replacement marker authorizes the old tree, including a promoted timeline and replica work. Retained instances keep custody. |
| 08 | Agree on the missed name. Normalize rclone's observed local partial suffix to the existing claim for ownership checks. An unproved partial holds custody. Unlinking work creates no inventory exit. |
| 09 | Agree. Resolve configured ancestors and target roots at the boundary. Members and archive claims beneath those roots keep the no-follow walk. |
| 10 | Agree. The existing surface reason gives the direct tenant owner the first recorded blocking place and its kind. Session output omits the locator, and logs use only the coarse code. The observation can be up to one scheduled sweep old. |
| 11 | Agree. A second wait timeout during worker abortion preserves the original application error. |

Directory admission remains conservative for unresolved local aliases and unproved members. The owner can see a blocked path, including an unproved legacy sibling, and decide how to disposition it under existing authority.

## Evidence and remaining scope

The material findings from the work are the faults and qualifications above, including the need to resolve only the configured root for archive claims. The real replica test caught an overbroad hold on a searchable data directory. The sweep now checks write ownership where it encounters actual work and checks the private mode of the work directory itself. No agents were delegated. The PostgreSQL process kill, stale PID, PID reuse and timeline promotion used disposable clusters or children. The creation-race witnesses include actual SIGKILL. The device test changes the device component of a legacy mark on the same inode. The rclone check uses synthetic names matching the review's observed local suffix.

The checked areas cover archive builds and claims, physical builds and pending work, configured spool and secondary publication temporaries, payload repair, restore staging and test jobs, retained or replaced instances, local partials and named upgrade images. Historical aliases without a proved binding, a disabled replica's unconfigured spool or secondary directory, and paused Gate B adapters remain open. Actual power loss, device remount, real-provider custody and the 24-hour workload were outside the run. Amendment 19 leaves the broader F-A19-58 wording and recording challenge open, including what counts as written, exact-cut text, and failure when the required evidence cannot be sealed.

I produced and reviewed realized engineering results from synthetic deletion, archive, restore and replica fixtures, process-level recovery witnesses and single-fault mutants. The null envelope excludes production data, provider behavior, unobserved filesystem configurations and retrieval or comparative-study measurements. The test findings apply to the named execution boundaries. The identifiable principal snapshots were F76 and seven successive P45R builds. The 41 distinct fault designs are single-fault derivatives of P45R. Early development runs overlapped edits, so their exact intermediate snapshot count is a lower bound. Repairs were selected against the stated behavior and rerun on the same fixture corpus, with no held-out selection.

For D1 and D2, I searched checkout workplans and history and the governing branch records by D-209, D-208, D1 1.22 F-3b and F-46.3, D2 1.18 §§3.5 and 10.8, the deletion workload, T84 and their recorded predecessors. D-209 records SC-16C8C-01 and the owner-approved F-46.3 reading for unprocessed spans. Astra's F-D207-R3-01 remains the nonblocking set-reporting wording residue in D2 §10.8, as D-208 records. Neither bears on the filesystem custody decision. No relevant D1/D2 tension was found in the searched records. External issue stores and private review transcripts were outside the search.

The changed product files total 11,537 lines, up 31 from 11,506. Removing the admission turn, status sweep and member whitelist reduced machinery. The bounded wait, crash-safe sibling publication, owner-visible custody evidence and configured-root boundary checks cost the extra lines.

## Runs

Runs used the environment's PostgreSQL 16.15 and Unix sockets, at nice level 19, with at most two test runs active. No requested socket check was skipped.

- `p45r-final-controls.txt` passed 65 tests. They include unchanged BK4, restored BK5, scope-key holds, work fencing, real process recovery, physical backup rotation, and X12. `p45r-x12-final.txt` passed three consecutive X12 executions. Two earlier single X12 runs also passed. `p45r-target-root-control.txt` passed the normalized rclone-target witness on the delivered tree.
- F76 witnesses are recorded in `p45r-f76.txt`, `p45r-f76-rechecks.txt` and `p45r-f76-target-roots.txt`. The normalized target rerun showed F76 reaching `complete` with the rclone-shaped partial still present and retaining `destroy_pending` after the lost-target attestation. Early fixture failures from the short socket locator and a single-record scope were corrected in the targeted reruns.
- `python tests/review_mutants.py --check-anchors` reported 3,304 definitions and **0 invalid anchors**. Removed the three P45 mutants for the discarded whitelist, retained admission turn and guard bypass. The final two shards (`p45r-mutants-final-0.txt` and `p45r-mutants-final-1-rerun.txt`) killed all 41 by their intended witnesses, 19 retained P45 faults and 22 P45R faults. Each run applied the registered edit in an isolated source copy.
- `p45r-adjacent.txt` passed four checks covering payload publication across a purge, archive-target exclusivity, disable-marker admission and the live archive-before-replacement path. The candidate runs reported zero real-host probes and zero fixture payload lines in the inspected product logs.

## Changed files

Product source digest as calculated by the mutant runner is `c3460f60d86d46006173db9365bc391a3a289a4993667b36c76fdec7337fa486`.

| File | SHA-256 |
| --- | --- |
| `src/upms/archive.py` | `5ce0c51f02cc92dad60311339f6443dff9bd726762b9faae8304712e16f3ef32` |
| `src/upms/backup.py` | `f6010d6fc26d9ad7ef1c3b3b7f4b65e0cafcf6980a75737b072ca4acb11dd7bc` |
| `src/upms/backup_work.py` | `971a879ca80152e0edcabc86bd540149278b256fbf6ae78fc0be7989e4cdacab` |
| `src/upms/backup_worker.py` | `b09c54999d222dc7ced9e6b604982416399fd7e3b73493a97d128e002983cfcd` |
| `src/upms/daemon.py` | `6d3da627f728dc56ae88eab2fdf68ed7b47e653c1dc108075a3336d1c320e22c` |
| `src/upms/deletion.py` | `d54c066b4ade52fd1b222969dfbc448be597e67640e89f2c99a3e7eeb407699b` |
| `src/upms/purge.py` | `c96606c1f9270997bdb7763916c635b988537542b1226c24b4d4502b4b12351a` |
| `src/upms/replica_backup.py` | `556fed6497c067612a3482f092f48cbf428bebff59af9122f56af4a874772ec2` |
| `src/upms/restore_command.py` | `53ce56625d9d1a9e5a13c719624aac8083e65b685692545b87c923f545ff1cff` |
| `tests/review_mutants.py` | `c4cc564f84a740015f72ed81eb164c3eaea550a72dfd699a62bcb3af300dc103` |
| `tests/test_archive_ops.py` | `a6b00ec9c7822b3af016be827c761aaefd08613636116c0093fc9b003c467d8b` |
| `tests/test_backup_work.py` | `4a4a1bd8248b1a32b14fbb19fb902e8c831f7ce84abafdaa4c84ec21e3362c9c` |
| `tests/test_deletion.py` | `cc8ec2d17e6ce80f067617a44e54924b052a8700b0e3eeead6730346744e921b` |
| `tests/test_keys.py` | `8113f53cfe232200ad5cddb395bb1495170d216bb9f17ab9e22174e09c82d1a7` |
