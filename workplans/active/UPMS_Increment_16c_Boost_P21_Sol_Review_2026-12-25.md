# P21 merged repair review · NO-PASS

25 December 2026 · GPT-6.2 Sol reviewing Claude's code and tests · SSDP 7.2.1

**Q1 NO-PASS · Q2 NO-PASS · Q3 NO-PASS · Q4 PASS · Q5 NO-PASS.** A logged correction committed and a complete answer escaped after the daemon had already detected the loss. The upgrade check accepted a new power to delegate a right.

## Findings

**F-B15-01 · Must repair before use · Q1, Q5 · §5.4 and V2.** I let a correction pass the last check at `committer.py:431`, terminated only the registry backend, waited for termination and made the daemon observe the fence before transaction exit. The caller got `fenced`. Another connection saw `committed` in idempotency and two new canonical records. The local log grew by one undecided operation. §14.2 can recover the decision. The runtime lock excludes an ordinary simultaneous upgrade. The owner can still see an edit take effect after a fenced reply.

P11 index start, binding, publication and retry and P20 canonical barriers run through the committer. I also observed a worker right persist as `sending` across that cut. Lease registration, outbox and projection progress have final checks on separate sessions. They all share the race. The check releases its mutex before transaction exit. With a replica, `replica.py:143` even sends another SET. Use the guard session for the protected commit or enforce the dependency in PostgreSQL. Check before BEGIN too, including lease and outbox transactions. Keep the late-cut correction as a regression.

**F-B15-02 · Must repair before use · Q1, Q5 · §§5.4, 13.2, U6.** In `daemon.py:2130,2203–2227` readiness promises some room. With a Unix socket pair, effective send buffer 8,192 and a 50,000-character result, I read one byte, terminated the guard and confirmed the sticky fence while the writer was blocked. Resuming the reader completed all 50,014 bytes including the newline. Private answers and keys can cross that boundary. The witness used a fixture peer and synthetic data. No unauthorized reader or concurrent deletion was exercised. Replace buffered blocking writes and flushes with nonblocking sends, check under the fence mutex at each actual send and close partial frames. Bound waits and cancel them on shutdown. Drop the 64 KiB readiness assumption. Keep §13.1's content-free release failure.

**F-B15-03 · Must repair before use · Q1 · §5.4.** Worker body writes now use the guard session. Requests have another lifetime. Pause after `Attempt.call` checks and before the client sends. A key request can still go out. Lose the guard during the scope lock query and `index_blocked` bypasses the check. The custody thread can still poll and acknowledge drops until exit. I found no demonstrated use of a revoked key. Gate the shared client at send, discard late replies and let confirmed exit clear outstanding custody under Amendment 4. Remove duplicate caller checks once the client owns admission.

**F-B15-04 · Must repair before use · Q1 · §§5.4, 14.2, 14.5.** The mutex orders detection against a local append. Backend death can still precede the write, and fsync follows the mutex. The off-site loop in `recovery_log.py:644` can initiate another send. Archive staging checks once, while `archive.py:457–481` uses independent transactions for pins and continues the snapshot. §5.4 forbids further work and new transactions. The authenticated prefix already belongs to recovery, and a pin delays destruction to protect the snapshot. I found no independent loss of acknowledged data or disclosure from those two effects. Stop new sends and builds on fencing, cancel the writer and close its pin session. Preserve crash cleanup. Document in-flight durability and pin expiry. Route the exact boundary for irrevocably submitted I/O to the D4 owner. The observed effects after detection require repair under either reading.

**F-B15-05 · Must repair before use · Q2 · §5.4 point 4.** On a current fixture I granted `EXECUTE WITH GRANT OPTION` on `pg_catalog.pg_switch_wal()` to `upms_core`. PostgreSQL confirmed delegation. `upgrade_in_place.check` accepted it. `db/schema_record.py:151–156` sees the same dependency for both grants. The check also accepted a new operator and conversion in `canonical`. Conversely an isolated `upms_unrelated` role alone caused refusal. Compare actual external privileges and grantability, reject unhandled object kinds outside `serving` and replace the prefix match with the four product roles and their membership closure. Add both controls. These were rolled-back final-check probes. I found no shipped step introducing that drift.

The code refuses duplicate rows and changed names of known steps before admission or mark settlement. No intact shipped name mismatch found. Keep the shared list check.

**F-B15-06 · Must repair before use · Q3 · §§14.4–14.5.** A damaged mark may follow success. Preserve the original and establish the latest trustworthy cut before accepting loss. An older cut can bring back deleted material. The README promises a complete last archive and reopening through resolution. The older build may refuse startup. The test substitutes step 40 and calls the writer directly. A final archive can preserve the contradiction. Replay contains its scope, and `restore.py:1234–1241` refuses resolution when a decision already exists. The test stops at an overview on the reopened instance.

Replace the promises with a tested second-configuration CLI transcript including separate recovery key where needed, fresh credentials, status, the second configuration and required `--reason` for acknowledgement and resolution. Keep contradictory scopes closed and name a stop for owner-directed repair if no consistent source exists. Test resolution and restart on the contradictory position. §5.4 point 6 forbids using unproven restore to undo a committed upgrade.

**Q4 PASS for the two repairs.** Marks and manifests share strict positive increasing integer steps. Fallback and restore share digest and table admission. The writer sorts by version. After confirmation the command checks a signed copy of the selected identity before the mark. Removal, substitution and truncation were refused. **F-B15-07 · README limit.** State the verification instant and the assumption of one signed build per ID with a stable kit. Normal builds draw a fresh ID. For exact byte equality compare whole-file digests across both reads. Remove the comment claiming every framing byte is signed. Keep the second look.

**F-B15-08 · Must repair before use · Q5.** The changed release test cuts after begin and before the final check. Requiring refusal there is sound. §5.4 forbids further service, release and new transactions. V2 explicitly requires neither effect nor decision at its logged cut. U6 supplies no blanket rollback rule for already submitted commits. Name the cut and remove “after the loss nothing commits”. Add the late cuts above. The real Unix U4 test now restarts successfully, then expects both replacements missing. It fixes the early read. F-B11-05 stays with the owner. Keep that observation outside the U4 acceptance oracle.

## Evidence and limits

Read P21 diff and report, B11 review, P11/P20 reports, merged paths and tests cited, README and mutant definitions. Verified ratification hashes and read relevant parts of D4 0.85 §§5.4, 9.6, 13.2, 14.2, 14.4–5, evidence 1.89 and amendments 1–6 and 8, especially U2–6, V1–4 and worker custody. Installed skills excluded by the brief. No agents. Material tool findings are included here.

Passed serving 21, worker loss 1, recorded schema 6, registry/manifest/target 4, U6 and V2 3, both recovery histories and Unix U4. The first upgrade module run had 25 socket-path setup errors in 33 tests. I reran selected cases with short fixture paths. An early restore run failed at server start. Unix U4 passed after shortening the temporary parent too. No Unix case cited as passed was skipped. No full suite.

I ran four single-edit copies of the merged control from the author's 18 P21 mutants. Removing the commit check, checking the answer once, omitting outside roles and ignoring the extension version each failed an intended assertion. The outside-role run also logged 13 errors, including a role collision after the first failure. Force rollback per subtest. Five code variants including control, one design. Timing cuts, catalogue edits and socket sizes were fixture conditions. I produced, ran and reviewed synthetic engineering results only. Null envelope for scientific outcomes, model selection, performance qualification, production recovery and gate evidence.

I searched local reviews, acceptance map, owner records and semantic history for D1 F-46.3 waiting coverage and F-46.2 withheld counts (D-209/214), F-39 editorial debt F-D122-01 and D2 study accounting SC-D205-R3-01 (answered, wording F-D207-R3-01 open). Worker custody belongs to D4. No new D1/D2 conflict found. I could not reach full predecessor history, private owner discussions or external issues.

### Input bindings · SHA-256

- `P21.diff` `1e008ea780aa0f17ccf9fab8ae5247e297eb976b2228e04cb01725c9c3d2b0cb`
- `src/upms/daemon.py` `93bb3e66f1e979ba9ec40d54be585aacd906c8e1c622c579e745d45e20b515f2`
- `src/upms/db/schema_record.py` `609bc8ebb5fa1b4fb9a681d8af2133d2fc0a01f80e72d71ffcffdd891f17d980`
- `tests/test_upgrade_serving.py` `2eb020f1f0944e92ad2b166d5c03bc5ef6a6ee514eb587d01f9e778166868e43`
- `workplans/active/UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03`
- `workplans/active/UPMS_Increment_16c_Boost_P12_Sol_Review_2026-12-25.md` `3eaf5ef665aafea6e98bff4a08e297939c883258e3f8a07484dc975e3310601a`
- `workplans/active/UPMS_Increment_16c_Boost_P21_Report_2026-12-25.md` `febb8569249efad2d179d1b3000f47924e6c71aff39c7f3a4a273c4124a17e3f`
- Review input manifest, 57 paths, SHA-256 `a439929d7043fc1dc6fb7fb2f2592a45c6b866119e65749430b047ce4cb69a0d`
