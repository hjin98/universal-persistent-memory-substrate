# P51R · Amendment 19 repair

26 December 2026 · SSDP 7.2.1 · Codex, implementer · F86 → P51R · for independent review

**SERIOUS CHALLENGE · D4 owner decision pending (F-RP51-01).** I agree with the review. A strictly contemporaneous target check under Amendment 19 §14.5 cannot reliably fit D4 §11.1’s 200 ms agent budget. F86 checked files in the request path. The reviewer’s local-backed remote fixture took 1.25–1.31 s. I propose “A protection statement may use a check at most two minutes old and shows when it was made.” P51R implements this provisional reading of D-230.

- **01, 04, 10.** The maintenance loop starts one observer at most once per minute. Its read-only worker has a six-second target-transfer window after launch and its own lease. L0, context, ordinary status and explicit backup status consume the dated in-memory result. Before a check, status says “not checked yet.” Failed and expired observations say “could not check” and keep past success visible. The Dated 3 fixture dropped from eight whole-file checks to five per build.
- **02, 06, 08, 09.** Retention orders by cut, then archive identity. It keeps and names a damaged or foreign predecessor and checks the required newer copies again before each other removal. It rereads the settings immediately before removal, outside target I/O. Older proved publications can use the signed identity and ciphertext digest at the recorded final name.
- **03, 07.** Each maintenance tick gives due publications priority. Retention-only failures, including a second-log outage, back off from one minute to one hour. A changed pending inventory resets the wait. Priority is evaluated at tick entry. A backup that becomes due during an in-flight retry waits for the shared writer to return.
- **05.** A later authenticated, committed disable releases the retired second-log requirement under D4 §§14.2 and 14.5. An uncommitted switch leaves that dependency in force. Receipt creation and reading, MAC handling and the receipt mutant were removed. Upgrade still selects the newest eligible proved cut and refuses an unusable selection.

Product Python is **2 lines smaller** than F86 (786 bytes larger). The two local `daemon.py` edits schedule observation and pass its cached result. `overview.py`, `logged.py` and `recovery_log.py` were untouched.

## Evidence and limits

- **F86 controls.** `p51r-baseline-consumers.txt` records one serving failure covering three consumers. `p51r-baseline.txt` records four assertion failures and two fixture interface or lookup errors. `p51r-baseline-additional.txt` records five assertion failures for committed disable, legacy verification, uncertainty, settings-lock behavior and duplicate reads.
- **P51R controls.** `p51r-controls-final.txt` passed 37 tests, including the serving consumers, maintenance reader, T175 retention checks and T177/BK-5 deletion trigger. `p51r-upgrade-replay-worker.txt` passed five tests covering U5 refusals, replay custody and transfer-worker compatibility. The earlier `p51r-compat.txt` run passed 42/43. Its outdated exact warning assertion now expects the check timestamp and passed in the final controls.
- **Mutants.** `p51r-anchors.txt` checked 3,462 definitions with zero invalid anchors. `p51r-mutants-policy-final.txt` and `p51r-mutants-integration-final.txt` record 16/16 intended kills (12 P51R and four inherited), with passing controls.
- **Realized results and variants.** I produced, ran and reviewed synthetic witness and fault results, including PostgreSQL over TCP, isolated local archives and rclone’s local backend. Material findings from the runs are above. No agents were used in this round. Two product variants were evaluated, F86 and its P51R repair, plus 16 single-fault variants of P51R. The null envelope excludes production data, the real owner tool or provider, cross-host replica operation, production-size latency, power loss and the full suite. Unix socketpairs used by the worker ran in the fixture. PostgreSQL used TCP.
- **Authority searched.** I checked accepted D1 1.22 P2/P11 and F-34 for retained evidence and objection coverage, the recorded D-65 durability lineage, and D2 1.18 §§11–13 for the latency envelope and degraded recovery. The D4 timing issue above is consistent with D2’s performance budget. I found no further D1 or D2 semantic conflict. Live pilot evidence and branch-only authority were outside the reachable record. The consolidated D-230 ratification file was unavailable in the supplied tree, so I used the brief’s ratification binding to Draft 8.

## Changed files · SHA-256

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `cc3d3aa2a55628fe004a22436ac722d53808022c3fbe2c46d147ae3425b37cbe` |
| `src/upms/archive.py` | `efec247e8b3fdc6772f8f2cffe8aaa532da6105766a63f3f72106cf49860c02b` |
| `src/upms/archive_ops.py` | `a87a6801e421e0713258c7a160fdf0241dcf85fd008d27fc6a20558ff0334698` |
| `src/upms/backup.py` | `11525134833a35ae665b2f9ebc462b6860a9dd2ed28eb6b86e62b7aa11bbe920` |
| `src/upms/backup_worker.py` | `088c341d63197cb9851c56b179bbd2e1f644994ab473b686300e18b2edc8de29` |
| `src/upms/daemon.py` | `bd697f27e077ffc938a4dce2da8b1e4d2dff802567cdc042e37be80f940bc48a` |
| `src/upms/upgrade_fallback.py` | `efafb21f1a483d86fce72604031f072f4e24ef4837abc1f412ac32e81fea35d3` |
| `src/upms/upgrade_in_place.py` | `798f16627f622bca287122fc54d8fcf9a1b019895ee653adced1914fb285819c` |
| `tests/review_mutants.py` | `ed0e42d677465aec26ae353985aadbd19f42033562cefc68a0830fd38ceecea6` |
| `tests/test_archive_ops.py` | `e23d1db983f1825a687f9b9b4cba7aa23d045be53e0ea961531f942a15b3d07a` |
| `tests/test_backup.py` | `d8dcca98878637456cd9c82f5162601cc94a904644755dff0962d9f74025e705` |
| `tests/test_backup_p51_policy.py` | `9092a6b31cdccce5a15338097ae6bac552059c3089c64d8f28cec8a0d9bf718e` |
| `tests/test_backup_p51r.py` | `5844828c7ebaddac77f20355c63da0e1b34e5697686f1e2b47405bfad0f66f62` |
| `tests/test_increment16c5_db.py` | `ba8d76dcf239096a5bda287c65f2ed9120e6afd2ae5907b64b405a2f582f82fd` |
| `tests/test_increment16c8e_db.py` | `8c8aee9065752f7ac6275cc97df8b9aab36207ef4bb595b83ac8a2ca65dc176f` |
