# UPMS P66R repair

26 December 2026 · SSDP 7.2.1 · F149 · Codex, author

The repair follows D4 0.85 §§13.1, 13.2, 14.2 and 18 with Amendments 14, 17, 21 and 26 as bound by D-226, D-229, D-232 and D-237. Amendment 26 draft 6 matched `c980bdf23a1077a27dfc90231ce047e908e38892a79dad858e3db3d1b7287311`. The baseline investigation used the findings in the P65/P66 Sol review.

| Finding | Repair and evidence |
| --- | --- |
| F-B65-06 and -05 | The bare permission receipt requires a direct request, a current matching revision and its authenticated decision at both selection and accounting. Ordinary logged receipts recheck the bound operation and current authority at accounting. A fence on a matching canonical row still runs while its log entry is unreadable. Its deadline requires current authority, even after the wait. Tests exercise a second permission change during accounting, an unreadable correction with an open send, the reissued child, and the original receipt-only proven-restore control. |
| F-B65-01 to -03 and the early replay part of -10 | A failed connection admission or an unexpectedly lost primary session establishes the outage. That rule marks staged and serving sessions. Wire handling applies the same rule to greetings, send rights, worker calls and reads. Restore step 3 retains its pause, and startup preserves registry refusals and M5. A configured replica stays closed if replay loses a session before activation. Matching retry bindings can supply phase fields, including for a restore child. The recorded startup hold still governs when its state read loses a session. A failed accounting lookup, sizing or write yields bare `release_unavailable`. |
| F-B65-04 | Only a completed applicable replica check earns elapsed-time credit. L0 samples its age without renewing it, and the current view respects a later loss. The fixture crosses the 300-second boundary with an older page sample and expires a stalled positive observation. |
| F-B65-08 | P65 compares whole client replies and exact controller errors. Its oracle binds the operation, its parts, decision, canonical row, effects and reply accounting. It checks the physical standby on both sides of confirmation and exercises delivery refusal with accounting usable on the already confirmed binding. |

The common rule removes the restore step's driver-class heuristic and the request exclusions that turned a send or index fault into a silent close. The established log and storage refusal boundaries still apply. Net product change is **+135 lines** across six files, including the authorization and accounting checks.

F-B65-07 remains a **SERIOUS CHALLENGE** for the D3 and evidence owners. The permission-deadline witness still injects its fence. F-B65-09 and the dispatcher owner-control accounting work belong to P65B. Its accounting calls need to preserve the current-operation check when carrying a logged result. C-18-37's evidence row, Claude review and owner acceptance remain open.

## Execution and scope

F149 P65 passed nine tests in 607.358 s on this host. Its decided-L control accepted each of the three isolated changes to the reply identifier, outcome and revision. The final P66R P65 run passed all nine tests in 667.699 s on the same shared host, 9.9% above the measured local baseline. The first full repair run took 647.517 s. The runs used `python -m tests` at `nice -n 19` with at most two test runners. Both physical standby cuts passed, including the separate accounted delivery refusals after confirmation. The baseline outage batch passed eight existing tests. The targeted F149 probes reproduced the program-failure misclassification, silent or mislabelled outage replies, loss of permission and accounting boundaries, and the stale archive warning. The original review supplied the reissue disclosure and fence controls. I corrected the child fixture's binding arguments and the fence control's reply shape before testing them against the repaired product and separate plants.

Whole `test_p47` (77), `test_logged` (38), `test_contained_restore_db` (12), `test_serving_exclusion_db` (33) and `test_deletion` (89) passed. The isolated runs of `test_overview` (97) and `test_backup_p51_policy` (13) also passed. Whole `test_worker_leases_db` passed all 66 tests in 211.385 s on its own cluster, including the lost index session. The first combined run's earlier modules had accumulated enough fixture data to exceed PostgreSQL's restart timeout and caused subsequent fenced errors. Six focused rechecks passed, including the two restore log-precedence controls and the deletion warning. The 26-case restore assembly and replica continuity recheck passed after correcting mock targets, the test restore's temporary-directory environment and the §13.1 expectations.

I compared two product states, F149 and its P66R repair, and ran 16 independent faults. The three decided-L output faults survived on F149. The 13 faults derived independently from P66R were caught. The three `p66r_reply_*` faults failed the intended whole-reply equality. The remaining plants reproduced the reissued receipt, reply after withdrawal, deadline disclosure, misrouted accounting failure, program failure treated as a pause, mislabeled index lease, silent greetings, hidden coverage outage, failed pre-activation start and renewed archive credit. The catalogue has 4,080 definitions and zero invalid anchors. Its 4,019 Python plants compile. The 61 existing SQL, C and Markdown plants had their anchors checked.

Whole `test_restore` (62), `test_restore_assembly` (70) and `test_replica` (90) passed, including C-18-37 and the pre-activation loss witness over Unix sockets. The corrected fixtures target the common connection factory and distinguish an accounted startup reply from bare `release_unavailable` when accounting cannot commit. The P65 accounting check distinguishes an injected failure before the write from a locally recorded entry whose confirmation is lost at the simulated commit cut. Both cases carry only the wire identifier and `release_unavailable`. The fixture sentinel reported zero real-host probes.

Material findings from the work and tools include the measured F149 reply disclosures, the three surviving F149 reply mutants, and the restored receipt's different canonical position. The permission proof therefore checks the exact binding, authenticated decision and result identity on both the original and restored instance. No agents ran. I produced, ran and inspected synthetic software results on disposable PostgreSQL, standby, log, key and archive fixtures. The null envelope excludes live owner data and custody, production workloads, capacity, timing guarantees and qualification.

I searched W22, W26, their owner decisions, and D1 1.22 §§11 and 16. The records settle SC-16C8C-01/F-080-01 (D-209), F-A4-14/F-A4-21 (D-214), SC-G0-01 for three surfaces (D-123), the P14 hidden deletion-preview disclosure (P24), and SC-D205-R3-01 (D-208). F-W26-01 on markers, F-D122-01, F-D207-R3-01, Amendment 6's single-span measurement and F-FS7-04 on T145 sizing remain recorded. I found no new D1 or D2 tension in the repair. The standalone D-208/D2 1.18 package, external issues and private deliberations were outside the inspected folder.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/db/serving.py` | `13626c94b4dddd53b04c57e76086397168ab098e6424594152814625586e2871` |
| `src/upms/daemon.py` | `697ccf680541e0e898a752ecf5cc621f04a91efb640793912d1608e826b7f406` |
| `src/upms/logged.py` | `6d3cb734ad01dd2ebdd4016262d8d22aec2385de728f1e0c8eb62d6073ac2021` |
| `src/upms/overview.py` | `c2ce403fd03f4587cd5b97ab44ef97f1a71ec65f15b79badcc7be3bca7bed88e` |
| `src/upms/restore.py` | `83f52d4dadd57459bd73a8b478cc290736cf1cdacd42371d9c305759e14692f9` |
| `src/upms/restore_coverage.py` | `16f25646621f17235a573a49f48fd69d9c69ac6425ebe09a04819dfc902d278c` |
| `tests/review_mutants.py` | `3dc322287f32e000c4ee1e2de003d8d72d45dd034299f057cfba9077da250ca3` |
| `tests/test_contained_restore_db.py` | `099050fe492b2c1038e5894e1630833f152be109ebec14e2cb72bc3f99c914b0` |
| `tests/test_deletion.py` | `8c7b82032bc901e51ad7e58017db037affc22f19c331cf97e9c9ab37d8475479` |
| `tests/test_logged.py` | `bc56d0e06bed6f78c7430256e0992107fbfc0058f61242054ad558e44b89330b` |
| `tests/test_p47.py` | `3cf8c0fa6fd8a5a9657e4fa3284551fa19e711b772ea67c52542c4c8a5179945` |
| `tests/test_p65.py` | `6fa56dfd0d6809f51dd04a32562bd41b335c094eeeab5d92a5eed9912f691cfc` |
| `tests/test_replica.py` | `02aaf6ad87f10cd6ebe8a77c651163650e96fdcf06f7b00bbf5143ec481ff5d4` |
| `tests/test_restore.py` | `0a6ef1e9041c542400d5c913eec40843266546d7a46a4d50ae217134d180dc54` |
| `tests/test_restore_assembly.py` | `2e98e9011192475a1467009e85c1f390953cf191bf4c2940cfa275bdb2e51fa0` |
| `tests/test_serving_exclusion_db.py` | `95f1fd04f72e6b9fb3786fa89104d541cd9b4df86a340b1e1818b7e73d568075` |
| `tests/test_worker_leases_db.py` | `2313b50e9aa0e4e653b0d340e8d535dc90a56f5f93a8b0f8c29cd23905110c59` |
