# UPMS increment 16c · Acceptance map (case W-22), revision 2

25 December 2026 · SSDP 7.2.1 · D4 evidence · **Prepared by Claude (AI, Opus 5.6); not reviewed; closes no case**

This revises `UPMS_Increment_16c_Acceptance_Map_W22_2026-12-24.md` ("the first map", commit `c3a776c`). It reads the merged tree F38: 31 finished pieces, no commit yet. Amendments 9 and 10 (D-220, D-221) were ratified while I worked and count as in force. F38 has only parts of what they ask. Rows not named in section 3 stand as in the first map.

## 1. Result

**W-22 is not ready to close.** Of 114 obligations, 75 are mapped and executed. The first map said 83.

| Group | Rows | Executed, old → new | Does less, old → new | No test, old → new | Not mapped, old → new |
| --- | --- | --- | --- | --- | --- |
| Core §16, invariants | 30 | 23 → 20 | 7 → 10 | 0 | 0 |
| Core §16, scenarios | 26 | 22 → 18 | 4 → 8 | 0 | 0 |
| Core §16, other closure items | 5 | 2 → 1 | 1 → 2 | 2 → 2 | 0 |
| Annex R17, invariants | 13 | 8 → 8 | 5 → 5 | 0 | 0 |
| Annex R17, scenarios | 23 | 17 → 17 | 6 → 6 | 0 | 0 |
| Annex R17, delivery parts | 17 | 11 → 11 | 5 → 5 | 0 → 1 | 1 → 0 |
| **Total** | **114** | **83 → 75** | **28 → 36** | **2 → 3** | **1 → 0** |

- **None of the 31 open rows reached "executed".** Most gained better tests. What they lack now is mainly a large run, a real client, a study, or code for a new text.
- **R13 now has a case** (W-45), so it moves from "not mapped" to "no test".
- **Eight rows went down:** T17, O3 and T169 (few producers run concurrently); T170 (no real compaction); T60 and ML1 (Amendment 9 asks for a status that no answer has); O1 and Restore evidence (open defects).

**How a state is given.** "Executed" needs a case, an assertion that I read in F38, and a record that the test passed on a named tree. A row "does less" if a case that carries it does less, or if a known defect in its own subject is under repair. In doubt I took the lower state. For rows that I did not re-read, the reading is that of the first map.

**A narrower reading exists.** W-22's own words ask only that each obligation "is mapped to executable cases". With R13's case and the new rows T169 to T173 in evidence §8, little is missing under those words (d3, d4). Which reading closes W-22 is for the reviewer and the owner.

## 2. What is still missing before W-22 can close

### (a) A test that can be written now

| No. | Rows | Missing | Smallest test that would do |
| --- | --- | --- | --- |
| a1 | T17, T169, O3 | Only `search`, `expand`, `get_evidence`, `discover` and `delete_confirm` run concurrently | In `AccountingCases.test_T17_concurrent_…`, a second batch: `get_context`, `get_overview`, `get_history`, `explain_access`, a key offer, `delete_preview`, `deletion_status`, one retried result; same assertions |
| a2 | T170 | After a fork and after a restart, only `search` is asked again | Two more moments, "forked" and "restarted", in `RetrievalCases.test_T149_…` |
| a3 | TE-02 | `get_overview` and the checkpoint in `get_context` have no pair of bounds | In `ArchiveRoundTrip.assert_bounds`, both reads at the size that fits and just below |
| a4 | TE-02 | No test asks `get_history` and `get_evidence` for a rendering's interpretation mark | In `StatusSurvives`, read an applied rendering through both and require it. **It will probably fail:** `history.py` has no such word |
| a5 | T16(a), O2 | U4: the real command restores over the instance only after the entry is decided | In `U4OverTheInstance`, the same before the first start. Its expectation on the lost text waits for d1 |
| a6 | T17, T169 | `explain_access` at a zero allowance may state `index` or `null` (8c:151). Amendment 9, A7, now asks for `index` | In `Tap.call`, accept `index` only |

### (b) A large run on the final commit

| No. | Rows | Run | Where it closes |
| --- | --- | --- | --- |
| b1 | T97, H1, TE-12 | 100,000 events and the burst of 1,000 deletions | Increment 16 |
| b2 | T168, RT11, R11, Purge evidence | The burst of 1,000 from an empty store | Increment 16 |
| b3 | T155, T168 and the same rows | Both beside 100,000 records | Increment 20 (D-217) |
| b4 | T159, RT10, R14 | Full F-ENV | Increment 20 (D-217) |
| b5 | T145, RT3, R6 | The full-size part, once d2 fixes its size | Increment 20 (D-217) |
| b6 | R13 | W-45: 60 saves in a small store and in one of up to 100,000 records, on the idle qualified host. The test must be written first | Not stated in the text |
| b7 | None of this map | BK-1 over 100,000 records; X6 with one capture per second | Increment 16 (D-217) |
| b8 | All | The whole suite once, with real Unix sockets | Before closing |

### (c) Code under repair, or not yet written

| No. | Rows | Point |
| --- | --- | --- |
| c1 | O1 | F-B15-01: after the serving session is lost, a commit can still land while the caller is told `fenced` |
| c2 | T16(a), O2 | F-B15-02 and -03 (answers and requests after the loss); F-B15-05 (some added rights are not seen); F-B15-08 (the release test's cut) |
| c3 | Restore evidence, T16(a) | F-B15-04 (log and archive steps after the loss); F-B15-06 (way back from a damaged mark); F-B18-04 (a stored "yes" is accepted) |
| c4 | D1 | F-B18-01 to -03 (a worker's key past its deadline; the barrier's clock; its first outcome); F-B13-05 (serving generation after a restart of the worker's child) |
| c5 | None directly | F-B15-07, F-B18-05 to -07 |
| c6 | T60, ML1, O4 | Amendment 9, A5: the status `degraded: n-gram only` beside number and names. Not built. Then one assertion next to 6a:832 |
| c7 | T159, RT10, R14 | Amendment 9, A4: exact, lower-bound and unknown sizes after a cut. Not built. Then T159's second run over four scopes |
| c8 | T97, H1, TE-12 | Amendment 10, default d: the live inventory in `upms status`. Not built. Then T97 reads it |
| c9 | Perhaps OV1 to OV3, T46, T56, TE-02 (P27); capture, search and reading rows (P28) | The review of P27 and P28 is running. I saw no result |

### (d) A decision of the owner, or a text not yet ratified

| No. | Rows | Point | Where it stands |
| --- | --- | --- | --- |
| d1 | T16(a), O2 | U4: a cleaned text that only a later copy holds is not recovered | Working notes for Amendment 11 |
| d2 | T145, RT3, R6 | 1,000 plans per sequence over F-ENV cannot be run | Amendment 7 draft 2 |
| d3 | T56 | The core asks for 50 scopes and places them in no slice. The slice's own form is tested | D3, next core revision (F-W22-07) |
| d4 | Outside the count | B1, C1, C2, DL2, T20 and T174 to T179 stand differently in core §§15 and 16 and evidence §8 | D3 and evidence owner (F-W22-08) |

### (e) An action by the owner

I found no row that needs the reboot. These need the owner's Codex client, sessions or judgement; the workplan closes them at increment 20. Putting them here and not under (b) is my choice.

| No. | Rows | Action |
| --- | --- | --- |
| e1 | D1, F5 | I-2: a stopped release never reaches the real client |
| e2 | T149, R9, T170 | I-1: the real client keeps its session key when it compacts |
| e3 | T150, R7.2 | I-3: share of turns without declarations. The bound (1 %) is a proposal until the owner sets it. The T3 report found no tool that computes the share |
| e4 | T173 | I-6: a scripted task with its cost beside its outcome |
| e5 | RT6, RT7, matched recall and continuity, coordination capture | The studies of evidence §§6.6 to 6.9 |

### New evidence rows W-37 to W-55

Amendments 9 and 10 add them. There is no W-42. Only W-45 carries a row of this map; the others are cases of their own and lower no row. **I found no test of any of these names in F38.** "Near" names a test that covers a part by its title or by what I read.

| Row | Sort | Missing, in one line |
| --- | --- | --- |
| W-37 | (a) | Three refusals of the language identifier, each sent again and saved once. Near: `test_large_capture_db`:161, 198 |
| W-38 | (a) | A scope both unresolved and contained: closed to the owner until both entries are settled. Near: `test_restore`:949, 1123 |
| W-39 | (c) | Refusals after a restore with the replica on; the reason `log_copy_unavailable` is not built |
| W-40 | (c), P31 | When deleting a whole scope waits an hour |
| W-41 | (a), after c4 | Work goes on after a worker's end, with growing pauses; a late result is refused. Near: `test_worker_leases_db`, `LastingWorker`, `Restarts` |
| W-43 | (c) | `get_context` keeps its pages across a publication (A17); not built, and no piece named to me |
| W-44 | (c), P32 | An event with several classes shows a locator and none of its text |
| W-45 | (b) | A save within 2 s and without index work: see b6 |
| W-46 | (c), P34 | Chinese text whose script cannot be told; index size and results are reported |
| W-47 | (c), P32 | A hidden newest checkpoint changes nothing but one fixed warning |
| W-48 | (c), P32 | The two starting points of overview and continuation |
| W-49 | (c), P32 | Changed grants: the owner sees all, a session its own |
| W-50 | (c), P32 | Earlier changes: an exact count, or `null` |
| W-51 | (c), P32 | The text of a line carries key, time and change, and nothing not permitted |
| W-52 | (c) | The live inventory in the status equals an independent one: see c8 |
| W-53 | (c), then (a) | Work that stands still. Partly built: the time without a worker is tested (8c:1257 to 1267), the age of the oldest due job for each kind I did not find tested |
| W-54 | (a), after c4 | Ends over leases by count and last reason, gone after 300 s. Partly built. Near: `test_worker_leases_db`:1447 |
| W-55 | (a) | Removals commit before saves that waited over 60 s. P28 took the exception out. Near: `test_large_capture_db.BarrierArrival` |

## 3. Rows that changed

Tests are in `tests/test_*.py`; "8c:518" is line 518 of `test_increment16c8c_db.py`, and 5, 6a, 6c, 8a, 8b, 8d and 8f likewise. "Runs" points to section 4.

### 3.1 New state

| Row | Old → new | Test and asserting lines | Runs | Why |
| --- | --- | --- | --- | --- |
| T17 | executed → **does less** | `AccountingCases.test_T17_CM1_every_result_producer_…`, 8c:199 (the setup can no longer be skipped), 267, 296; `…_concurrent_calls_…`, 8c:486, 518, 526 | R2 | The skipped call (F-CTR-07) is repaired. Concurrency covers five operations; the evidence asks for every agent-facing result |
| O3 | executed → **does less** | As T17 | R2 | T17 carries it |
| T169 | executed → **does less** | As T17; `AuditDelivery.test_T17_CM1_CM3_…`, 6a:1046, 1068 to 1071 | R1, R2 | As T17. Now in §8: CM-1, CM-5, T17 |
| T170 | executed → **does less** | `RetrievalCases.test_CM_2_…`, 8b:968, 976, 981; `…test_T149_…`, 8b:1021 to 1023 | R3 | A compaction is simulated as the next call. §8 now names CM-2 and T149, and T149 does less |
| T60 | executed → **does less** | `CoverageConditions.test_T60_…`, 6a:814, 815, 832 | R1 | Number and language are checked. The status that A5 adds is not built (c6) |
| ML1 | executed → **does less** | As T60; its other cases as in the first map | R1 | T60 carries it |
| O1 | executed → **does less** | T10 and RL-1 as in the first map | first map | F-B15-01 concerns "fenced single-owner commits" itself |
| Restore evidence | executed → **does less** | `SurvivingLog` and `ArchiveOnly` in `test_restore`, for example 757, 766, 802, 887 | R4 | F-B18-04, F-B15-04 and -06 are open |
| R13 | not mapped → **no test** | Only near it: `test_capture`:154 (the quota check reads no record while there is room) | not checked | W-45 maps it (b6) |

O6 keeps its state although it names T17. Its own part, the flood and the disk reserve, is asserted at 8c:556, 557, 574 and 584 (R2).

### 3.2 Same state, new ground

| Row | State | Test and asserting lines | Runs | Still missing |
| --- | --- | --- | --- | --- |
| O4 | does less | `CoverageConditions.test_O4_each_incomplete_state_…`, 6a:725, 733, 755, 767, 778, 787, 800 | R1 | Its own test is new and complete for this slice. T60 carries it too: c6. The delta ends by a simulated time, not by its span count |
| D1 | does less | Rows T02, T13, T156 | first map; R4 | e1, c4 |
| F5 | does less | Row T63 | first map | e1 |
| H1, TE-12 | does less | As T97 | R2 | b1, c8 |
| O2, T16(a) | does less | `U1Interruptions`, `test_upgrade_one_transaction`:377, 380, 395 to 397; `U3Registries`, :525 to 528; `U4RestoreAfterTheUpgrade`, `test_upgrade_serving`:330 to 337; `U4OverTheInstance`, :422 | R5 | `upms upgrade` now upgrades. a5, c2, c3, d1. "Only what was made durable" is checked by the order of syncs |
| TE-02 | does less | `StatusSurvives`, 8d:834, 842, 854, 884; `ArchiveRoundTrip`, `test_contained_restore_db`:415 to 452, 513 to 528 | R6 | a3, a4. The key offer's text (F-CT6-01) and repeated rows (F-RT4-02) are repaired |
| T56 | does less | `AuditProjection.test_T56_a_gap_of_1000_commits_…`, 6a:966, 969, now at L0 and L1 | R1 | d3 only |
| T97 | does less | `PilotYear`, 8c:2137, 2148, 2268, 2276, 2294 | R2 | b1, c8. Passed with 2,400 events and no burst |
| T173 | does less | `AuditDelivery.test_T17_CM1_CM3_…`, 6a:1077 | R1 | e4 |
| Purge evidence, RT11, R11 | does less | As T155, T168 | R2 | b2, b3 |
| T155 | does less | `PurgeWorkload.test_T155_…`, 8c:1717 to 1726 | R2 | b3. The part for increment 16 (A12: no background store) is what this test does |
| T168 | does less | `PurgeWorkload.test_T168_…`, 8c:1786 to 1795 (burst), 1823 to 1847 (overload), 1931 and 1943 (crash), 1963 (failure) | R2 | b2, b3. Passed with 8 deletions |
| T145, RT3, R6 | does less | `SeededSequence.test_T145_small_…`, 8b:1825 to 1827, 1849 | R3 | b5, d2. 12 records. The class was `IndexSequenceCases` in the first map |
| T159, RT10, R14 | does less | `DiscoverEnvironment.test_T159_…`, 8c:2384, 2388, 2400, 2417, 2431 | R2 | b4, c7. 240 records. The embargo window (F-RT4-04) is there |
| T149, R9 | does less | `RetrievalCases.test_T149_…`, 8b:1021 to 1025 | R3 | e2. The first map found no test of this name |
| T150, R7.2 | does less | As in the first map | first map | e3 |
| RT6, RT7 | does less | Rows T160; T142, T150, T163 | first map | e5 |
| Matched recall; coordination capture | no test | Only tests of the study tools | none | e5 |

### 3.3 Still executed, but a piece changed the test or its helper

| Row | Asserting lines read | Runs |
| --- | --- | --- |
| T04, R1 | 8b:3175 to 3188, 3229 to 3240; 8f:747 to 787 | R3, R4 |
| T13 | `CorruptionCustodyCases`, 8b:2369 to 2371; `test_restore_assembly`:1674 and 1734 (two later captures, bytes compared), 1704, 1876 to 1913 | R3, R4 |
| T156 | `test_index`:994 to 1003; `test_restore_assembly`:830 to 855 | R4, R7 |
| T84, DL1 | `test_deletion`:282 to 307, 404 to 423, 486, 504; 5:119 to 136 | R7 |
| T36, T46, OV1, OV3 | `test_overview_replay_db`:251 to 260: value, author and status must now stand on the same line (F-CTR-08) | R8 |
| T171 | 6a:1092, 1093 | R1 |
| RT8 | 6a:1716 to 1721 | R1 |
| T148, T167, AC1, RT5 | 8a:825 to 833 (sizes recomputed from the received bytes) | R9 |

Other mapped tests kept their text, but a shared helper changed: `create` (CO1, T55), `call` (T172, X25), `selected` (X24), `restore_copy` (RL-1), and the start helpers of T13(g) and V-16. I did not read those assertions again. My comparison follows helpers within one file only.

## 4. Runs that these rows rest on

Few logs name their tree. Elsewhere the folder's name is the only link. "Same" means that the test file, or at least the test bodies named here, equal F38's.

| Key | Module | Tree | Result | Test text against F38 |
| --- | --- | --- | --- | --- |
| R1 | `6a` | M27 and M30 (folder names) | 78 passed, twice | Same |
| R2 | `8c` | F29 | 36 passed, default sizes | Same |
| R3 | `8b` | F34 (folder name), with sockets | 91 passed | Same bodies; two other tests differ |
| R4 | `test_restore`, `test_restore_assembly`, `8f` | F36, with sockets | 49, 51 and 18 passed (1 of 18 skipped) | Same |
| R5 | `test_upgrade_one_transaction`; `test_upgrade_serving` | F33; F36 | 33 and 12 passed | Same |
| R6 | `test_contained_restore_db`; `8d` | M30; F37 (folder names) | 3 and 29 passed | Same |
| R7 | `test_deletion`; `5`; `test_index` | The merge of 31 pieces; M29; M27 (folder names) | 49; 23 (4 skipped; the file has process classes that need sockets); 45 (1 skipped) | Same bodies |
| R8 | `test_overview_replay_db` | Piece P27, by its report | 2 passed | Same |
| R9 | `8a` | F27 | 33 passed | Same |

Of these, only `test_deletion` ran on the product as it stands in F38, by the folder's name. The product changed after the other runs, by P28 at least. More runs were under way. So b8 is not a formality.

## 5. Findings of this revision

| ID | Finding | Owner |
| --- | --- | --- |
| **F-W22R2-01** | `get_history` and `get_evidence` show a rendering without its interpretation mark, by a search of the code. TE-02 as Amendment 4 writes it asks for the mark on every rendering "where they apply" and calls its named surfaces examples. Not run (a4) | Implementation, or the text's owner |
| **F-W22R2-02** | The first map gave T17, T169, O3 and T170 more credit than their texts allow. Corrected here | This map |
| **F-W22R2-03** | Amendments 9 and 10 make T60, T97 and T159 ask for more than the product has (c6 to c8). D-220 and D-221 say so for the code; the brief of 25 December names no piece for these three, nor for W-39 and W-43 | Implementation |

Of the first map's findings, F-W22-01, -02, -05, -07 and -08 stay open, -08 without its part (d); F-W22-03 is open in part (a3, a4); F-W22-04 is replaced by Amendment 8's parts U1 to U6; F-W22-06 is settled for O4's own test and, at the product's boundary, for T149; F-W22-09 is answered by W-45; F-W22-10 is settled for the evidence by A13; F-W22-11 is built, with open defects (c3, c4).

I raise no new SERIOUS CHALLENGE. d1 is the one that P12b raised.

## 6. Texts

Those of the first map, section 3, and these three. I compared each hash with its owner record.

| Text | SHA-256 | Owner record |
| --- | --- | --- |
| Amendment 8, draft 9 | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | D-219 |
| Amendment 9, draft 5 | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | D-220 |
| Amendment 10, draft 3 | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` | D-221 |

Amendment 7's drafts and the working notes for Amendment 11 bind nothing.

F38 is identified by the SHA-256 of the sorted SHA-256 list of its 491 files under `src` and `tests`: `cde48647dab8179dff392975c0a204baa63bd053b049fc24cd74c628f6fa7686`. The first map: `e28fb353a6e5ce7fd2218140553564946365802c229b598d57ba079b416faf6b`.

## 7. Limits and required statements

- **Material findings.** F-W22R2-01 to -03. No agents.
- **Null envelope.** I ran no product test and produced no realized result. I reviewed gate evidence: the assertions named in section 3, the last lines of run logs, and the reports and reviews of the pieces, many of them by search only. Not examined: the tests of rows that section 3 does not name; evidence and core line by line; Amendments 9 and 10 beyond their records, their changed evidence rows and the clauses cited here; mutants; whether a passing test would fail on a wrong product; the review of P27 and P28. The defects in list (c) are as their reviews state them; I did not check them in the code.
- **Variants.** One classification, with the first map's four states. After seeing the rows I added one rule: a known defect in the row's own subject lowers it. That moved O1 and Restore evidence. A first count, before Amendments 9 and 10 were ratified, had 78 executed, with O4, T60 and ML1 among them and R13 not mapped. No other variant was compared.
- **Tensions with D1 and D2.** The map rests on D1 and D2 only through the case texts. I took over the first map's register and looked in the records read here for more. Settled as recorded: SC-16C8C-01 with F-080-01, F-A4-14, SC-D205-R3-01. Open: F-D122-01 and F-D207-R3-01 (wording), the single-span limit of Amendment 6, and F-FS7-04 (T145's size; D2 §9.4 fixes none). Found in the piece records and not in the first map's register: P14's challenge on hidden records in the deletion preview, against D1 F-46.2, answered in code by P24. I could not reach GitHub issues, and made no new search of the history or of other branches.
