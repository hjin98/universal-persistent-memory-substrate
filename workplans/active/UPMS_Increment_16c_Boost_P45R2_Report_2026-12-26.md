# UPMS increment 16c · Boost P45R2

26 December 2026 · SSDP 7.2.1 · Codex implementation candidate for Claude review

The D4 0.85 and evidence 1.89 base files match D-209. The accepted amendments are 1–10, 12–17, 19 and 20, including D-226 through D-231. The work addresses the F79 review `UPMS_Increment_16c_Boost_P45R_Claude_Review_2026-12-26.md` at SHA-256 `82c72e6b620c857b0df45e9b5a5a05eafe6be39d6099f22ecacd134f492b6718`. Deletion states, backup exits and record schemas retain their governing meanings.

| Finding | Judgment and repair |
| --- | --- |
| F-RP45R-01 | Confirmed. A complete F79 physical restore over an earlier physical restore with a linked parent erased the retained instance. Configuration now resolves the data parent once and aligns credentials located inside it. Publish, retained-path lookup and discard use the same path. The raw locator remains an operand for Gate B checks and the digest still binds the original TOML bytes. The linked-parent regression checks old-instance-only content and a restored payload. |
| F-RP45R-02 | Confirmed. The minute previously throttled both page streams. One sweep now processes deletion and key pages against the same custody observation, with a five-second page budget. A page already in progress finishes. A later sweep resumes each stream at its last committed or examined page, and a sweep visits each row at most once. The budget does not cancel an in-flight filesystem or database operation. The earlier F-02 regression now checks the existing 64-key limit per planning page and still checks that planning stays outside the commit lock. |
| F-RP45R-03 | Confirmed. A readable historical parent with an absent data directory and no reserved sibling or upgrade work is checked before creating a lock. A former root with sibling work is still checked. Permission errors still hold custody. |
| F-RP45R-04 | Confirmed. Only configured targets are inspected as work areas. Removed targets, including rclone local backends, hold through their existing inventory rows. BK5 still verifies the attestation exit. |
| F-RP45R-05 | Confirmed. Configuration refuses a symbolic link in the data-directory component, with a diagnostic naming `data_dir`. Links in the parent are resolved. |
| F-RP45R-06 | Agree with the review's distinction. The revised BK5/BK11g fixture holds an actual restore reader at a loaded job, observes `purged_live`, kills the reader and requires an absent job directory at `managed_complete`. F79 also passes the repaired witness. The earlier startup witness still checks staging custody and removal. The injected status argument is gone. The local fixture uses a shorter spelling of the same directory for PostgreSQL's socket and gives the dead job's custody up to ten seconds to settle. |
| F-RP45R-07 | Confirmed. Direct owner status names the held place and says that a backup or restore is running. Permission and other failures keep their distinct diagnostics. |

The sweep uses the private staging-parent proof for archive claims and the separate marker for an archived replacement. Spool and local physical-work files no longer need marks. Secondary publication retains its mark. Restore and test-job fencing share the file-lock routine. The product change is three lines smaller than F79. In the parallel pieces' files, `backup.py` changes archive staging path handling only, and `restore_command.py` changes work paths, test-job locking and the custody cleanup around restore. `restore.py` and `overview.py` were untouched.

## Evidence and limits

I produced, ran and reviewed engineering results on disposable filesystem and PostgreSQL fixtures. In addition to the seven judgments above, the executions found socket-path limits in the restore fixture, a clock leaking between paging tests, a Gate B fixture that matches physical path spelling, and an older test that limited retirement to 64 keys per sweep. An initial mutation survivor exposed the missing transfer of the raw locator to Gate B. The tests now check that transfer. No agents were delegated. The null envelope excludes real providers and rclone, power loss, real device renumbering, production and 24-hour capacity qualification, and paused Gate B effects. The wider F-A19-58 wording and evidence questions remain open, as do unresolved active local aliases, legacy siblings whose ownership cannot be proved, and disabled-replica work areas outside the configured repository.

Five main source variants were exercised along one lineage from F79 through three intermediate P45R2 builds to the delivered tree. Edits addressed the failing trajectories and reused the synthetic fixtures. The registry source-tree digest is `fc1465fb3444284d4b6014b255986c8540c83617eb041221bcc91f560e9838fc` for F79 and `b92ad520fc51b7334f11bca7f9f35c42047023d75aceec8ae54057fc1cf5f483` for P45R2. Mutation runs applied 52 distinct registered single faults to isolated copies of the last intermediate and delivered builds, using one intended witness per execution. The two repeated mutations brought the total to 54 executions.

For D1 and D2 I searched the local workplans, prior P45R report and review, ratification records available here, and semantic history for D1 1.22 F-3b and F-46.3, D2 1.18 §§3.5 and 10.8, T84, the deletion workload and predecessor identifiers. D-209 records the owner's F-46.3 reading for waiting spans. The prior P45R report records Astra's F-D207-R3-01 as a wording residue in D2 §10.8. Neither bears on this filesystem repair, and no relevant D1 or D2 tension was found in the searched material. The hash-bound D-208 package branch, external issue stores and private review transcripts were outside this copy and search. The decisions here rely on D4 custody and restore behavior.

- F79 failed the data-link, paging, former-parent, removed-target and busy-diagnostic witnesses. The whole linked-parent restore lost the predecessor after two successful commands (`p45r2-f79.txt`, `p45r2-f79-linked.txt`). The repaired BK11g witness passed on F79 with the short socket fixture (`p45r2-f79-job-short.txt`).
- The 97-test combined run on the preceding product build had two fixture failures, the paging clock and Gate B's synthetic path spelling, plus P47's three expected failures. Both fixture cases passed on rerun. Unchanged BK4, the BK5 attestation, scope keys, configuration, restore logic and the startup staging check passed in that run (`p45r2-final.txt`, `p45r2-routing-final.txt`).
- The 49-test run on the delivered product passed 47, including the complete backup-work module, the two physical restores with the linked parent, X12 and T84. It exposed two stale test assumptions. BK11g expected immediate completion after the kill and F-02 counted a page's 64 keys across the entire sweep. The revised BK11g passed. All five page and startup controls passed. X12 passed three times, twice on the delivered product. The final Unix-socket runs had no socket-related skips (`p45r2-candidate.txt`, `p45r2-job-candidate.txt`, `p45r2-page-controls.txt`, `p45r2-x12-repeat.txt`). The 23 final backup, BK4, BK5 attestation, scope-key and P47 cases passed with P47's three expected failures (`p45r2-integration-final.txt`).
- Registry check found 0 invalid anchors among 3,341 definitions (`p45r2-anchors.txt`). The P45 family shards killed 22 of 24 on the preceding build and 23 of 23 on the delivered build. The delivered build killed both first-shard survivors after the raw-locator repair and a stronger former-root test, plus two startup and protection-status mutants. All three F-02 mutants also failed their intended checks. This covers all 47 registered P45 family variants, including the seven added here, and five related variants (`p45r2-mutants-0.txt`, `p45r2-mutants-1.txt`, `p45r2-mutants-recheck.txt`, `p45r2-page-mutants.txt`).

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/archive.py` | `11b9a3fad0a673ec31034fde44a6dc88ca212c4efcbc3b60cb5087dd02c1871a` |
| `src/upms/backup.py` | `1557e1faf653e710306e8aeb42b5dd906e9bb6987b856f0c88acc103f9caa2e7` |
| `src/upms/backup_work.py` | `e5f722c98d3518dd5b518751698f88e3990507f6aa915df3d89246e8f58ad3cc` |
| `src/upms/config.py` | `062fe6fec874c9580992db29bcbf8436f0f9391d2abd39b53cb962517b018bf4` |
| `src/upms/deletion.py` | `8e30083f534d4c77aae1996984e2a0fc45484181e009bdb8b7ca9df7c81da567` |
| `src/upms/gateb_entry.py` | `4a2cc6e3e46d08e5b33c5b699941a67fd102d5e55fa4643b72c72c1e915d5769` |
| `src/upms/keys.py` | `67c5317edff9511de1a4e5d33234ddebe71859dba102ea0b74a18c00de44465d` |
| `src/upms/purge.py` | `7a0e612bd0aa3e66f5735cbffdfefed52396c86f562ea7bbff6b2732fd9e77d6` |
| `src/upms/replica_backup.py` | `f61a0fd5ad3b559482e9b2ecd3df94afecf49b6d1fc16b3c1f1f26c18d525525` |
| `src/upms/restore_command.py` | `b279f81c82676f8ae51f9e9de015ef28bd6703623f6f55a5f12570400fd29823` |
| `tests/review_mutants.py` | `cf80069525dffa482a5a17e8fe487da6e718c4ba2e9642e279cf22c7ed07f3ea` |
| `tests/test_backup.py` | `588ee4b7cee748109e9a48feafeff431148000ac3fd047ea7ff4051c1355b624` |
| `tests/test_backup_work.py` | `18ca0c1a0413943308dcb32c1d0f8a0f0eeb33f190ca92fef87c6b771395bd11` |
| `tests/test_increment16c5_round1.py` | `cf96cdd57acb42c33b54fc3be50dcb1cb7047da8cd353cdf684ac0c4a87c67c3` |
| `tests/test_restore_assembly.py` | `2d4287c99ccf2c01b51c44da93f2777a320c5a3f5470cf51a6a753fd2392d512` |
