# T154 · upgrade serving, large capture and planted faults

26 December 2026 · SSDP 7.2.1 · D4 test repair on merged F154 · Codex author

## Findings and changes

- **Upgrade serving.** The failing cases share a schema-40 fixture running today's code. The first reproduced failure was PostgreSQL `UndefinedTable` on `canonical.opening` in `add_rendering`. Migration 49 creates that relation and `canonical.open_span`. D-219, T16(a), says “The instance is at schema 40, with history, restrictions, tombstones, the records of V-54, an undecided log entry and at least two archives.” The fixture now supplies an empty opening view and the ordinary span projection during predecessor writes and reads, dropping both before an archive or migration. The current-schema rendering control passed without either adapter.
- **Upgrade fallback with a contradictory outcome.** Its predecessor writer also reached the newer retention journal and tried to index a mock observation. The adapter now rereads the kept archive's bytes without creating an observation, as required by the schema-40 cut. Amendment 23 (D-234) governs the journal in the current writer. Amendments 17 and 26 distinguish an outcome conflict that contains the scope from a proved inability to apply a known outcome that keeps the restore closed. The fallback still checks separate serving and the conflicting scope's refusal.
- **Large capture.** F154 already passes the four cases from F153. Amendment 18 (D-238), §12.5, says “A replacement of at most 4,000 spans (initial default) gets its span rows in the first commit and is open at once.” A longer one gets no span rows there and waits to open. The P17 case uses 4,000 spans. W-93 supplies the complementary waiting and opening checks. P28 already sets `opening=None` on its stand-in. Both P36 cases passed with W-55's requirement in force, “both removals commit before any of these saves,” with a simulated 61-second wait.
- **Socket capture.** The wider run exposed two more cases in `Processes`. Without a reference tokenizer in the disposable daemon's data directory, D4 §13.1 accounting refused capture as `release_unavailable` before any identifier could start. The fixture installs the supplied pinned encoding. The public-path assertions still require a saved capture and a reaped identifier.
- **Reissue.** The fixtures now append the interrupted requests to an isolated copy of the source log. Truncating the shared writer's acknowledged prefix during teardown correctly triggered its damage guard. Amendment 26, C-18-37, says “Keep accounting usable for those checks.” The database fault now blocks only the initial lookup. Amendment 14, §14.2, says “Authorization and post-restore admission still come first.” If the original entry needed for authorization is unreadable, the control expects a log refusal without a phase. It still requires the deadline refusal when the child's individual entry is unreadable but the original can authorize it. The wrong-operation control keeps the original readable.

These are the material findings from the test traces, source inspection and mutation runs. No agents contributed findings. All changes are in test code.

## Planted faults

| Fault | Disposition |
| --- | --- |
| `p51_unsealed_result` | Killed by the readable result that identifies another backup. The null-seal and Discovery controls remain. D-230, §14.5, requires “its bound sealed result.” |
| `b5_unverified_current` | Killed by the observed move after a failed partial check, even though final bytes would verify. D4 §14.5 steps 2–3 require verification before the move. The separate remote witness was omitted to respect the rclone configuration restriction. |
| `p42_reissue_error_untyped` | Killed by a raw I/O exception injected at reissue's read boundary, beyond the lower store's own mapping. The check requires a typed outage without a new entry or a lost hold. D-226, §14.2, says “Report the first required step that is blocked.” |
| `p20_failure_keeps_its_frames` | Killed by the retained text-bearing exception at the database write. The earlier frame scan excluded the injected test frames. |
| `c16c_r1_reserve_keeps_staged_bodies` | Dropped as a byte-for-byte duplicate of `c16cm2_reserve_bind_only`. The retained fault was killed at bind. The control also checks the staged body table. |
| `p39_outcome_without_authorization` | Killed when authority is withdrawn after replay has read the committed row but before choosing the dependency refusal. |
| `p47i_unreadable_child_skips_its_fence` | Killed by the child-only unreadability control. It keeps the original readable and holds both resolution locks. The mutated retry timed out behind the lock instead of returning the fence refusal. |
| `p47b_dependency_beats_fence` | Survived and was dropped. The mutation bypasses the watcher's first check on an immediate error, but the reply handler rechecks the same fence against its original deadline. The original W-66 test stays. |

## Evidence and limits

The author produced, ran and inspected realized synthetic replies, canonical rows, archive and restored state, process exits and mutation results. The null envelope is disposable PostgreSQL, key stores and archives, synthetic notes, simulated outages and test subprocesses. The large-capture run used the 1 MiB default. Production upgrade, restore and key custody, 10 MiB timing, live remote providers and independent review stay open.

| Run log | Observed result |
| --- | --- |
| `large-baseline.txt` | 43 on unedited F154. 41 passed, including the four named cases. Two socket capture cases failed at the missing tokenizer. |
| `large-controls-final.txt` | 9 passed, covering the four named cases, both socket cases, deferred failure custody, W-93 restart and opening, and the C-18-37 owner-control refusal. The 4,000-span redaction took 0.85 s and its companion took 0.74 s in this run. |
| `socket-capture-final.txt` | Both socket cases passed again after the explicit check for the tokenizer setting. |
| `upgrade-serving-final.txt` | All 17 passed on the final tree, including the daemon-drain deadline case. The run emitted socket ResourceWarnings during restore tests. |
| `upgrade-serving.txt` | Intermediate module run. 16 passed. The contradictory-log case reached the stale journal mock. |
| `upgrade-witness-r2.txt`, `upgrade-predecessor-final.txt` | Two passed in each run. Current-schema rendering and damaged-mark recovery in the first, and contradictory-log recovery and old-side give-up in the second. |
| `upgrade-archive-controls.txt` | 3 passed. Schema-44 publication, exclusion of an unproved newer archive and upgrade refusal on a damaged or contradictory log. |
| `reissue-controls-final.txt` | Both revised reissue controls passed. |
| `anchors-final.txt`, `procedural-syntax.txt` | 4,175 unique retained definitions, all anchors unique at their replacement step. Python compiled, SQL and 46 PL/pgSQL bodies parsed, C passed syntax checks and the Markdown anchor matched. |

The runs used `nice -n 19` and at most two concurrent test runners. The final socket cases ran over Unix sockets using a short name for the scratch directory. The fixture sentinels on the completed controls reported zero real-host probes. Seven retained faults were killed through their named tests in `mut.py`. The full traceback in `mutant-p47i-trace.txt` locates the timeout in the new child-only check. Disposable test and source copies were removed after the runs. The initial term scan was broader than the requested file exclusions. It returned no matches from the excluded reference files.

Compared six successive upgrade fixture states from F154 through the retention adapter, four reissue control states from the first expanded control through the authority correction, and three socket fixture states from the F154 baseline through the pinned encoding and explicit check for its setting. All used one product version. The eight fault variants were separate single-fault derivatives of F154, including `c16cm2_reserve_bind_only` as the representative for the removed duplicate and the retired W-66 fault.

Searched D1 1.22 §11 and F-46, F-50 and F-53, the D-209 reading, D-214, the local W22 and W26 records, and semantic history for tensions against D1 and D2. Found SC-16C8C-01 and F-080-01 on waiting spans, settled by D-209, and F-A4-14 and its successor F-A4-21 on hidden coverage, disposed of by D-214. F-W26-01 marker wording and F-D122-01 editorial debt remain open. W22 records the D-208 disposition of SC-D205-R3-01 and the open F-D207-R3-01 wording and D-216 single-span study limit. No new D1 or D2 tension was found. The bound D2 text on its separate branch, hosted issues, owner deliberations and retrieval studies were outside the available inspection.

## Changed files and SHA-256

| File | SHA-256 |
| --- | --- |
| `tests/review_mutants.py` | `cd3261dd8604d12b479cff03b00ed74c1a9cfd4743290f9a55fa3063a9a2db22` |
| `tests/test_backup.py` | `edb1946c83bd395c3d4a46837e3e3d14b20a705088472b6b30451bb2c8c01ea5` |
| `tests/test_backup_p51.py` | `bb93fbbb45b5bf96d8fcda1322c8fcf12a46acfc618033b707d835a1285c6b88` |
| `tests/test_increment16c_db.py` | `8c725f058939b9450978bdfa07f4ec7a0355755c087a19e0ca536c3a9f0a0283` |
| `tests/test_increment16c5_round1.py` | `ec807afa53cbe45f0ed5ea42770546baa5411eb05ce2323e78602cb226c29389` |
| `tests/test_large_capture_db.py` | `cdd51540b221a0fe215dac97a0994212c581d9e4546b3b6e9ca35c7414994143` |
| `tests/test_session_capture.py` | `f03670a5537baaeff4fdc27ab49175bd1bb65650c84f0665ca4f759f911ab4b6` |
| `tests/test_upgrade_one_transaction.py` | `48459087a36aabdce6c59df84d1b14c4cecf69af0c47f08debb600d36a5d91e6` |
| `tests/test_upgrade_serving.py` | `358bd08d71d5c777712e884b9b855ba2b651774db9dcbb7d4684bdaed5806b53` |
| `tests/upgrade_child.py` | `f15706cede4e7f0f584100ebe5301c4eb76779076e9bdd7d554fcce2bc97f0ad` |
