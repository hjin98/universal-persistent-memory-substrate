# P72R · Every holder of a text registers, and no watchdog ends a healthy service · 26 December 2026

Governing SSDP version: none (no `protocol_version` is assigned). D4 implementation on the merged state F153. Author: Claude (Opus 5.6). This is a proposal for Codex's review; the author accepts nothing. In force: Amendments 1 to 23 and 25 to 27 of D4 0.85 with evidence 1.89. Input: the Claude review of P72 (`176426aea8551598b3eb21bd67468ef5fda1ad901010183c5ebe75a3cc2115c0`) and its trial (`f62600f548f00bd914072a1dc03ec1e84e18c72a22cec703504a2e0add82dabe`).

## What was wrong and what changed

| Finding | Repair |
| --- | --- |
| F-RP72-01, holders | Six places opened a text, label, vector or key where no removal could see them. They now run inside `Committer.reading`, entered before the snapshot that authorizes them: the label step, the backfill of older mentions, the refresh of vector bodies, the preparation of a key offer, the key for an index worker, and the fields opened for a worker. The last three are new; the review did not name them. |
| F-RP72-02, watchdog | Removed, with `deadline`, `limit` and `overdue`. I searched Amendments 11 to 27, Amendment 4, D4 0.85, evidence 1.89 and core 6.34. They say that `upmsd` "may end the process". No sentence asks for a timer that does. |
| F-RP72-03, language tag | A tag correction still fences rights and drops caches, but does not wait for readers. Core §9.4 counts it as leaving vectors usable, because §12.3 withdraws only older analysis entries. |
| F-RP72-04, page used again | If a removal met this read after the page was built, the page is built again. A control that removes nothing leaves the page, as before. |
| F-RP72-05, tests | `discard` and `clear_frames` have a test and a planted fault each. |
| F-RP72-06, wish | Left. |

**Where I did not follow the trial.** It registered the refresh inside a snapshot that was already open. A removal between the two was then invisible, and the withdrawn segment key could be unwrapped from the old snapshot after the confirmation. The fault `p72r_refresh_registered_late` rebuilds that order, and the key is then opened. The refresh now takes one reader and one snapshot for each body. The trial also registered the whole label step, with its wait for a processing turn. A removal would have failed its deadline while nothing was held. The step now registers only from the opening to the publication.

**The failing upgrade test** (`test_F16C6B01_upgrade_keeps_partial_rendering_custody_until_each_purge`) is a fault of the test. It turns a current store back to before step 36 by dropping columns, but left the view of step 49, which reads those columns. A real store without step 36 has no step 49. The test now removes both steps and expects both to be applied. The product is unchanged there.

## Every holder in `upmsd`, and how a removal reaches it

I read the code for every opening and then recorded each opening at run time, with its callers, in six modules (`scratch/p72r/audit_wide.py`; logs `audit-*.log`).

| Holder | How a removal reaches it |
| --- | --- |
| Reads for an answer: expand, search, history, evidence, overview, context, coordination and status pages | Registered in `Delivery.read` (P72); the send right covers the bytes after it |
| Rendering capture; preparation of a correction or redaction | Registered (P72) |
| Label step, backfill, refresh, offer preparation, index key, index fields | Registered (**new**) |
| Replacement opening; language detection and its child process | Not registered in this tree. Codex repairs them in P71R |
| Index worker processes | Their leases; a lease ends with the worker's word or its exit |
| Hub projection, purge rewrites, key rotation, stages, stored results of a repeated write | Work under the commit lock, so none is under way when a removal commits |
| Restore resolution, re-issue and pending log entries | Work under the operations' lock, which every logged removal also needs |
| Vector cache and key cache | The barrier empties them at the commit |
| Publication of payloads, `restore_repair_payloads`, repair checks, replica and log copies, physical backup | Handle sealed bytes only: no key and no opened text |
| Archive build and check, physical restore, upgrade | Another authorized purpose, with its own custody rules |
| A search plan (the caller's own query); a stored key offer or deletion preview shown again | **Not registered** between its opening and the start of the delivery; see below |

## Open points and weak points

1. **Stored offers, previews and plans.** `continued_offer`, `referenced_offer`, `referenced_preview`, the fresh preview in `status_page`, and `load_plan` open a stored document shortly before the registered delivery. I left them. They hold the caller's own words, record identities and states, and no text of another record. A barrier does not withdraw them; the purge clears offers and previews later. If "protected content" in Amendment 21 is read to include them, five calls need a registration.
2. **A tension between two texts.** Amendment 16 (D4 §11.3) says that "an unrelated control alone does not cause reassembly". Amendment 21 (D4 §15) asks for a fresh unwrap and opening after a barrier. For an unrelated removal both apply. I followed the later and stricter text for removals, and Amendment 16 for all other controls. The owner of the text may want to say so.
3. **A strict reading of F-RP72-03.** Amendment 21 names "deletion, redaction and correction". Read strictly, a tag correction could need the clearance of holders of older analysis entries. No text or key is withdrawn by it, so I did not.
4. **A reader that hangs keeps the removal pending** until it ends or the service is restarted. The restriction itself is committed. Core §9.4 allows this.
5. **More readers mean more waiting.** Offer preparation can hold for up to about 1 s while the label is embedded. A removal in that time waits, and may answer `barrier_deadline_failed` and succeed on the retry. An offer that meets the removal of a record it was reading is refused and can be asked for again.
6. **"Gone" means unreachable.** Python does not overwrite freed memory. The tests show that nothing reachable holds the text when the reader ends.
7. The late first page (`compact`) still uses finished rows after a removal, without excerpts and filtered again. The review of P72 judged that correct; I did not change it.
8. P71R and this piece meet in `daemon.py`, `delivery.py` and `lifecycle.py`; P55D meets it in `index_jobs.py`, `deletion.py` and `lifecycle.py`. After the merge, `test_Q4_5_…` in `test_increment16c6b_db` must run again: only there do the registered language detection and F-RP72-03 act together.

## Checks

Product Python: **-11 lines net against F153 (36 added, 47 removed, changes of indentation apart)**, README lines apart. No migration and no contract change.

All runs used `nice -n 19` and at most two test processes. Every one is on the final product code.

| Whole module | Tests | Result |
| --- | ---: | --- |
| `test_deletion` | 89 | OK |
| `test_lifecycle` | 28 | OK (skipped=2) |
| `test_release` | 23 | OK |
| `test_hidden_changes` | 50 | OK |
| `test_opening` | 23 | OK (skipped=1) |
| `test_increment16c6a_db` | 84 | OK |
| `test_increment16c6b_db` | 22 | OK |
| `test_worker_leases_db` | 66 | OK |
| `test_daemon` | 36 | OK (skipped=4) |
| `test_readers` | 7 | OK |
| `test_committer` | 42 | OK |
| `test_coordination` | 24 | OK |
| `test_overview` | 97 | OK |
| `test_gateb_routing` | 71 | OK |
| `test_increment10b_db` | 60 | OK |
| `test_increment11e_repair_db` | 19 | OK |
| `test_increment16c7_db` | 16 | OK |
| `test_increment16c8d_db` | 30 | OK |
| `test_contained_restore_db` | 11 | FAILED (failures=1) |

The first nine were asked for; the others hold code that I touched. **The one failure is not from this piece.** `test_C18_37_a_reissue_names_the_outage_at_each_step_and_goes_on` ("the step was never reached") fails in the same way when the whole module runs on the unchanged F153 (`base-contained.log`), and passes alone on both. It depends on the order of the tests. I left it and its code alone.

Logs: `DEV/logs/boost/P72R`. The audit logs come from the same state.

There is no module `test_label_index*`. The label tests stand in `test_increment10b_db`, which ran whole. The skipped tests need Unix sockets and must run outside the sandbox: `test_lifecycle` (2), `test_opening` (1), `test_daemon` (4).

New tests: seven in `tests/test_readers.py` and `test_p72r_a_page_opened_before_a_removal_is_built_again` in `test_hidden_changes.py`. The holder test lets each of the six steps reach the point where it holds an opened text or key, and then lets the owner confirm a deletion. It expects the committed restriction, the answer `barrier_deadline_failed`, and success on the retry.

Removed: `test_p72_reader_watchdog_ends_the_process_at_the_read_limit` and its fault, which is listed as retired.

**Planted faults.** All 14 `p72r_` faults fail at the intended assertion. So do the two that I anchored anew (`c13b_fence_unsent`, `c16c7_r2_skip_refresh`) and six earlier ones on the changed code (five `p72_`, one `p49_`). All 4,135 anchors are valid.

| Fault (`p72r_`) | What the test saw |
| --- | --- |
| `label_`, `backfill_`, `refresh_`, `offer_`, `index_key_`, `index_fields_unregistered` | The deletion was confirmed while the step held its text or key |
| `refresh_registered_late` | The withdrawn segment key was unwrapped |
| `label_registered_early` | A reader existed during the wait for a turn |
| `label_kept`, `page_not_discarded`, `frames_not_cleared` | The text could still be reached when the reader ended |
| `tag_correction_waits` | A tag correction failed its deadline |
| `page_used_again`, `every_barrier_rebuilds` | One build after a removal; two builds after an unrelated control |

## The four questions

**Material findings.** The three unregistered holders beyond the review, the wrong order in the trial's refresh, the fault in the upgrade test, and the tension of point 2. I started no other agents.

**Realized results.** Only synthetic test, fault and audit runs. Examined: every opening in `src/upms` by reading, and the openings that six modules reach at run time. Not examined: Unix-socket paths, real stalls of an interpreter or a KMS, the full W-90 matrix, timing under load, Codex's two files after P71R, and Gate B code. No gate evidence was prepared.

**Variants.** Two implementations were compared: the reviewer's trial, by reading and by one planted fault, and this one. Within this one, the change of the replay of a decided correction was dropped as without effect. The test fixtures were corrected four times after failing runs (the answer format, pending purge work, the descriptor of the vector body); the expected results did not change. Selection followed the texts and the fewest lines. No data were held out or reused.

**Accepted D1/D2 authority.** The work rests on D3/D4 and evidence texts and makes no consequential judgment from D1 or D2. I therefore searched for no tensions there.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `d6e4ec2d6fe5d3ead060c0fbe961f6bfc8227938fb7cf13e0165b93360713ddb` |
| `src/upms/committer.py` | `829d41b118b115cde482d712fa2b59703c3161a4b1a11b50a072f9eaa5526691` |
| `src/upms/coordination.py` | `6146e13d3d063d92ca5b1cdf335278638fd5d67827e702ab55a41360ccb14694` |
| `src/upms/daemon.py` | `65b185871c296226d902c8ea7344880f1f8ba202bd677b8e8c6e92e226f870de` |
| `src/upms/deletion.py` | `1f2f8e2370477c3b485a167c175a0d0342186ee9355eb2b45b8fed8d2bf003a2` |
| `src/upms/delivery.py` | `596be9de844006ecc6a50d186fa5d60cd1df0801515caa2ada8d6535c83fb671` |
| `src/upms/index_jobs.py` | `c4b696f842e3994020d53b32feb34ed1ac8efd555cd925cc0296774502580918` |
| `src/upms/label_index.py` | `50a5aeb81e5ea9ca2dfd4e4830bca714f597685407424eefa801844c1394e630` |
| `src/upms/lifecycle.py` | `2e8966a45d25472ad37eca017ac01463d56d8215cca17383a0501190b1fb97e5` |
| `src/upms/overview.py` | `7aa4aaec7a2dcc4f67c9a05583eda280d7336a333beb98aef17294e511415556` |
| `tests/review_mutants.py` | `45f5e128cf931edbd5f66a9a937f009abb9d40e9f4c2c9192016c640b3939591` |
| `tests/test_hidden_changes.py` | `13fcdcb02e7cc806a3a8c331077d00dafdf6e4d670fbc48d468b3f4291fa68ec` |
| `tests/test_increment16c6b_db.py` | `764b402194e8ae1534d1e5ae17d396cf7384481e8082d0b7f9a910ed292ecfc0` |
| `tests/test_lifecycle.py` | `d3c0847ce13b727f8f7c5b0dcf7fba6e2dbca467bf5b3d72cffe36c889d9d547` |
| `tests/test_readers.py` | `d4cf6e7487089127abcd16c685cb6c7e81cda63c585eb4b496e421e92b06f6ad` |

Outside the product: `scratch/p72r/` (run and audit scripts, product diff).
