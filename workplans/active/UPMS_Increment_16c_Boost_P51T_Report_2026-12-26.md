# UPMS increment 16c boost P51T · dated backup checks

26 December 2026 · SSDP 7.2.1 · F100 working copy · builder evidence for Claude review and owner decision

## Authority and scope

Built provisionally from `UPMS_D4_0_85_Amendment_23_Draft_9_2026-12-26.md`, SHA-256 `9232023dae9913369c6f88151b7e837f6aef1a66fbed712a367bfa806c2ffa83`. D4 0.85, evidence 1.89 and core 6.34 with the owner-bound amendments named in the brief govern. The D4 and evidence base hashes match the copy. The P51S Claude review and its trial diff were inputs, with SHA-256 `604f975a664cac5e2f819ca6a50ef1721decb4b94a634f645bf8b318a1c51895` and `0c25a4415a1656525cfc2ec6da413d5ea32a2dc981b8a4d3820530e21e2dfb01`.

The change rests on Draft 9 §14.5, from “Which archives” through “Work,” and the protection rows and warnings in core §12.7. “Two dated facts” supplies the publication read credit and independent listing clock. “Listings and several archives” fixes scope at entry. “Doubt” supplies one durable closure, startup settlement, the reset boundary and the two later entries needed for recovery. “Limits” gives 30 days and 120 seconds of elapsed age. “Work” supplies separate background turns and retry pacing. BK-6 supplies the test and fault definitions.

**SERIOUS CHALLENGE F-RP51-01 remains with D3/D4 and the owner.** A19 calls for evidence for each statement. Dates from earlier looks implement the pending vote. For a No, withdraw dated protection and its observer and return to the A19 rule through a forward build that still recognizes 0046. D-219 forbids undoing a committed schema upgrade. Existing publication evidence retains its format and can still support A19 verification. A binary that predates the new registry step will refuse media carrying it.

## Findings and changes

- F-RP51S-01 and -06 through -08. The target cache tied listings to a short full-read budget, discarded useful dates on errors or restart, and reread damaged and newly published copies. A durable table now records look scope, order and closure with per-file summaries. Publication contributes a verified digest or stream date. Start dates use the Linux boot clock for age. A failed read waits 120 seconds initially, with another minute after each repeated failure on unchanged listing facts. A listing has its own bounded worker beside the full-read worker. Durable slots serialize each kind through closure.
- F-RP51S-02 through -04. Status separates publication history from credit, selects among eligible off-machine copies, uses only the chosen archive’s look dates, and reports record-only absence without a date. The replica row again displays its check time. L0 uses the same selection and reads local indexed evidence without contacting an archive target.
- F-RP51S-05. Tests and planted faults exercise independent windows, no renewal of a read date by listing, dating at entry and wake after a scheduled backup. Added checks cover final-name scope, mismatched places, interruption, clock steps, the two-check doubt rule and its reset cases. A local look now binds the actual directory descriptor to its result, including when the configured pathname is replaced.
- Migration **0046** is locally next free. Its empty table and sequence are transactional. Under D-219’s later-step rule, the exact former current registry through 0045 is admitted for migration and archive restore. The existing upgrade and restore checks still apply. The private source-stage profile remains outside this result. The lead must renumber this step and its registry evidence alongside P53 and the other migration. Generated schema included, the change is **447 net product lines**. Durable order, closure and scope, its bounded read projection, and publication proof binding cost the most.

## Evidence and limits

- **49 passed**, `p51-final-binding.txt`. Dated-look DB and dispatch cases, published-remote no-target reads, publication races and digest/stream credit, local descriptor binding, P51 controls, migration admission and the recorded schema.
- **7 passed**, `older-final-binding.txt`. All six named older regressions plus the in-process BK-6 remote failure and staleness witness. The socket-dependent cases ran on Unix sockets.
- **3 passed**, `l0-wording-final.txt`. Paged L0, replay and context limits. The stand-in tokenizer charges 16 tokens for the proposed N line and 15 for the prior wording. The pinned tokenizer charges 13 for either. The synthetic checkpoint gives back the extra stand-in token per rendering. The first-page and size assertions stay in force.
- **9 of 9 killed by their intended cases**, `p51t-mutants-binding.txt` and its nine individual logs. They cover read renewal by listing, listing alone clearing doubt, failed-look date and absence faults, forgetting open looks, credit from an earlier entry, a shared window, closure dating and a missing scheduled wake. The product source fingerprint is `42492c8093032092e8037f3e1e5a3851a01d3ecc0f3fbd7a00ec3d6d007e28cd`. Anchor checks for the 670 definitions touching the changed product paths found zero invalid anchors.

The results are realized software evidence that I produced, ran and inspected. Null envelope: synthetic PostgreSQL and files, controlled clocks and target faults, a fixture adapter standing in for off-machine storage, and both CLI/L0 paths where indicated. No agents or external storage services were run. No production provider, real upgrade, physical restore, host suspend, large-file cost or general 200 ms latency qualification was attempted. The L0 fixtures check the existing budget path and output agreement. Disk pressure initially triggered the reserve guard. I kept the guard and reran after space returned.

Variants: one product lineage from F100, including the final local descriptor refinement, and nine single-fault overlays of that same final source. Stream and provider-digest routes are cases within that lineage. I also measured the two warning wordings with both tokenizers. The P51S trial diff was read, with no separate build of it.

I searched the local D1 1.22 text, ratification and Astra review, the semantic history, and the available D2 decision and review filenames. D1’s D-65 restore-gap obligation and the recorded retrieval-translation challenge were the relevant nearby records. No tension specific to dated archive protection was found against those D1 records. The exact D2 1.18/D-208 package, later ratification bundles absent from F100 and external issue records were outside this copy. The local search does not establish their absence elsewhere. An early broad grep included excluded reference filenames and returned no lines from them.

F-A19-63, F-B33-01, F-A23-09, D-172 and F-A23-20 remain open. Legacy copies whose publication place cannot be recovered, including an unproved alias, can remain uncredited. The pilot supports a daily hour change, so the schedule fixture establishes continuity of dates and credit, with the existing twice-daily-period threshold. It cannot exercise a change of period.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/archive_looks.py` | `c064c6cd264e6d560b271b5d4ccadf00a97e816e3ba417f4844431bfbd4d20da` |
| `src/upms/archive_ops.py` | `1178a9b01f29dd94ada26cc02c1283710415aab12234eb4d0a7a0faae8a4e08c` |
| `src/upms/backup.py` | `eda1de14473e5b176452ea00ad8d5482b97141289a7f6e3c7898a93c8bec0560` |
| `src/upms/backup_worker.py` | `d8fcf2e72212c2bd31defb655cde40dbea84f375721ea0e39f6378ddb3eb95c2` |
| `src/upms/daemon.py` | `892458223ddf3d5494efc0e69b9257dd3545af31bea1f98f09585180c52eaa64` |
| `src/upms/db/migrate.py` | `00df54f0c1440c3d14cb2ac5339ac2f66f98976efd5e4ca00ab51abb002b19f4` |
| `src/upms/db/migrations/0046_archive_looks.sql` | `dffef602c3ecdd86a31a9e69b02b2c813630279e8425e872a6d74dc8015ddd21` |
| `src/upms/db/recorded_schema.json` | `567fb2816ac968794a5640e3f62269fd7cf747ac92a04441465fb057ccbfe223` |
| `src/upms/overview.py` | `2433e9a159c4f7a8114f66b73f273f47e177c04351c81c69a0921b3edf0226a5` |
| `tests/review_mutants.py` | `4730061d3f98856b3dc7fde9d93d8e41cbbe985e2234a885732b2b4a9b9c908b` |
| `tests/test_archive_ops.py` | `598af8ac8bff30db0aa2174b8f88b18f4ea2af22e57a78023f0c137f59c647dc` |
| `tests/test_backup.py` | `c7c05fc4a2f28e911d8fd5d00b5996531eaea9dba60625e5c2f0775bced5f9b7` |
| `tests/test_backup_p51_policy.py` | `8f5b341ff71b501a66d84709fcce6173026009e59da2ccda7b02242eeb8ad618` |
| `tests/test_backup_p51s.py` | `0f04df474a6ae562279f9148f350240e53e5bb7a6c6dabca76ff0b308b421586` |
| `tests/test_backup_p51t.py` | `d6ae2e63a088f6d1ab28605e356431a0e17d6d03a4dca033cfdca64bd14eb71d` |
| `tests/test_increment11e_repair3_db.py` | `b09e2fbed92c296f096389448db6798fcec9a6a0b828fc1e7b5fd6d4bb96f136` |
| `tests/test_increment16c8b_db.py` | `5fc2939f67d51a9bc3c0b7cdba487f6bff61af643b1ec4befc759f29269539be` |
| `tests/test_increment16c8e_db.py` | `c3be5c7c6411afa6a9ffc928c5e1bff8e0dea0a29e8eeda6e155804529a603ce` |
| `tests/test_increment16c8f_db.py` | `4ec459542fa1b7b007acc54668f333ca7ee6d0871065196e2718fcd4ca8e5f97` |
| `tests/test_overview.py` | `51bdb0a2b76059ccded597baabbf99324c253b6bfe366daab777c110c4d5c68c` |
| `tests/test_overview_replay_db.py` | `fa685b8aa6f22da9cf24b8ae93803ca3f3fb66633b4bf445f5fe52b14e1331ae` |
| `tests/test_upgrade_one_transaction.py` | `eeaa5926ec5ecebc542e240f745e7aa6f871a787f63a2ef4c35c9a68ed584343` |
| `tests/upgrade_child.py` | `06715d46ff3866e09bd75ed9bda2e223061b360a3b1201e3dde31de0795812b0` |
