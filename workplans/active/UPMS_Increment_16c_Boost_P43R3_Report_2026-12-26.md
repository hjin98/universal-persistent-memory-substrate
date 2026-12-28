# UPMS increment 16c, piece P43R3: P43R2 carried over to the merged state with Amendment 14

26 December 2026. Written by the implementer (Claude). This is a report, not an acceptance. An author cannot accept its own text or code, and a review by the same model family is not independent.

Basis: the merged state F83. Governing texts: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20. I read Amendment 14 for the log refusals (its passages for §14.2), and Amendment 13 for §6.2 and RL-1. I did not check this piece against Amendments 15 to 17, 19 and 20. No contract, table, column or dependency changed.

## 1. Each change of P43R2

| Change of P43R2 | Now | Reason |
|---|---|---|
| -01: `Committer.require_free` before a processor gets input, in `capture._capture` and `coordination._prepare_offer` | Carried over | F83 still ran the language processor and the embedding for an identity that a pending entry holds |
| -02: `recovery_log.answers`, a refusal that always has `pending` and the request ID | **Dropped** | It contradicts Amendment 14: both fields only if an authenticated entry of this request still waits for its decision. `_log_answers` and `_reply_errors` in F83 do this |
| -02: a failing log is typed everywhere | Changed | F83 still let the raw error out in five places. They now use F83's `_log_answers`: `_reissued`, `_settle_cancellation`, `restore.replay`, `restore.resolve` and the pass after a disable |
| -02: a complete damaged frame keeps its identity reserved | **Dropped** | F83's `_reload` already keeps it, by refusing until the next start. §14.2 (a) to (c) are rules for the start, and Amendment 14 keeps the refusals for proved damage. So the repair while the service runs is gone |
| -02: `append` no longer reads the log again when it fails | **Dropped** | F83 needs that reading: it can then prove the entry and answer `pending` |
| -02: `reconcile(known=...)` | Carried over | On F83 a reconciliation while the service runs still threw away the local rest when neither copy held all entries that the writer had seen |
| -02: a conflict found by the settlement closes the replica; `known` and `resolve_unresolved` run under the operation lock | Carried over | F83 settled outside the part that marks the conflict |
| -03: an attempt of which nothing landed reserves nothing | Carried over | Unchanged in F83 |
| -04, -05, -06, -09: the search for Chinese fragments and corrected spans | Carried over as it was | F83 did not change this code |
| -07: a new text is owed from the commit on, before the decision | Carried over | F83 still queued it after the decision. Now in both branches of `_resolve` |
| `_decide` and `_after_commit` without a request ID | Dropped | Not needed without `answers`, and Codex's code calls them with it |
| `test_restore`, `test_increment16c5_db`, `_round1`, `_round2`, `16c8b_db`: changed fixtures | Dropped | F83's `_reload` checks only after an uncertain append, so these tests pass unchanged |
| Tests that expected `pending` and the request ID | Changed | They follow Amendment 14 now |

No place was left where the ratified text does not decide.

**Size:** 184 product lines added, 138 removed, net **+46** (without the README). The aim was +43. P43R2 saved lines by removing the separate wrappers in `logged.py`; that saving went with `answers`.

**For the reviewer:** inside `replay`, `resolve`, `_settle_cancellation` and the pass after a disable, any `OSError` becomes the log refusal, also one that does not come from the log.

## 2. Runs

Over TCP, niceness 19, at most three processes. 16 to 18 GB were free, and no test failed for lack of disk space.

| Run | Result |
|---|---|
| `test_logged`, `test_recovery_log`, `test_p47`, `test_restore`, `test_replica`, `test_committer` | 245 tests, 41 skipped, all others pass |
| `test_session_capture`, `test_deletion`, `test_lifecycle`, `test_capture`, `test_index`, `test_structure` | 233 tests, 4 skipped, all others pass |
| `test_increment16c8a_db`, `test_increment10b_db`, `test_increment10b`, `test_coordination`, `test_increment16c8a`, `test_daemon`, `test_index_e2`, `test_t145_db` | 218 tests, 9 skipped, 1 error: `RetiredNamesMirror.test_S6_…` needs a Unix socket |
| `test_increment16c5_db`, `_round1`, `_round2`, `test_increment16c8b_db`, `test_contained_restore_db` | 143 tests, 22 skipped, 1 error: `RewriteHorizon.test_F16C5R2_01_…`. PostgreSQL was still writing its files to disk at its start limit. The class passes alone (3 tests) |
| New tests on F83's code | They fail, as they must, except two that add evidence only: `test_RL1_d_j_…` and `test_recovery_log.Known.test_a_complete_damaged_frame_…`. `test_p43r2_one_truth_for_each_formula` fails there only because the function does not exist. The four `test_W58_…` tests of P43R2 were not run on F83 (for P43R2 they were run on F71, and F83 has the same search code) |
| Mutants: 22 `p43r2_`, 24 others whose anchor or test list changed, 4 of the log wrappers | All 50 fail in their named tests |
| Anchor check | 3425 definitions, 0 invalid |

Two mutants of P43R2 are gone with their code (`p43r2_damaged_frame_settles`, `p43r2_answer_without_the_identity`); `p43r2_reissue_check_is_internal` replaces `p43r2_log_failure_is_internal`. The three P43R mutants that P43R2 had removed stay, because F83's wrappers stay.

`test_recovery_log.Known.test_a_complete_damaged_frame_…` failed in its first run, because it expected the wrong exception type; I corrected the test.

## 3. Open

- **With Unix sockets:** `test_replica` (above all `retry_replica`), `test_restore_assembly` (not run here), `test_increment16c8a_db.RetiredNamesMirror`, `test_increment16c6c_db.RoundTwoMirror` (not run here), the 76 skipped tests of the runs above, and the mutants `c15a_operation_without_remote_ack`, `c15a_decision_without_remote_ack`, `c15a_replay_waits_for_unrelated_log_work`, `c16a_void_outcome_recovered_as_commit`.
- After a complete damaged frame the service refuses logged work until it is restarted. For an ordinary (not restored) instance the daemon passes this error on untyped, as in F83. I did not change that.
- Still open from P43R2: X22 with fences and release checks; X10 V4; for W-58 a job that is resumed after its worker ended, and the warning of a restore without its payload; the missing hint in `get_context`.
- The whole suite was not run on this tree.

## 4. Changed files against F83

| File | SHA-256 |
|---|---|
| `src/upms/analyzer.py` | `402ac9f9fb01b5afbb16ed32ada74e5a05a27b48262c8b21b825d38d95605e91` |
| `src/upms/capture.py` | `335d0c6958bd243de4f70b9cb130893fda0960521c19d14166d553031f092197` |
| `src/upms/committer.py` | `712ffaf75d7ca0aadcffa653c42793401c9d988243d4055cc143d3bc14b088f1` |
| `src/upms/coordination.py` | `75e9815f996e621449c2fb8aabed8768f5ad84a294978394d7e3b2826f954b2d` |
| `src/upms/daemon.py` | `a3dcb53e5d9c583b34ce40739ba97fd26d700b59c07002cbd7afd68878947031` |
| `src/upms/index_jobs.py` | `854f846497dd727ed3ba1c9551b2395ba89abecf54c5283a3885e267083a4657` |
| `src/upms/index.py` | `efdc2bcdf061279cbc597e7c33f0175cc87aa94199bd948ea9af12060cd99ef2` |
| `src/upms/index_reference.py` | `3cf9aae3201bf60b7a329fcd400e56b3aaf1d553ebaf43a725ffa5db2a1fd514` |
| `src/upms/lexical.py` | `dcec206cf84bcf2b534ee7da0e2eac8d02f6f926b52bcdabeb210e088d5a403b` |
| `src/upms/logged.py` | `69c4b81ad0093aa697e8639212433359091ce5d63d537705e46e3df3249759f6` |
| `src/upms/recovery_log.py` | `99ff0c5740610e1596eed2e71040b0dd8b7de5ff4e578d9b444c7a3f308c4123` |
| `src/upms/restore.py` | `d99bf34aeea294431dfe32617554b196772adf0077bf325f10a458e5eeeb32b7` |
| `src/upms/search.py` | `b8a74b8ec72e49737614bfb07cfacbd834a883dbd42b16547160e21d75c51f2a` |
| `src/upms/README.md` | `cf1bb368e859ec4a1106daabdc734ba226c7268eb686664d55935e9d039b0145` |
| `tests/review_mutants.py` | `21623b423c096f1698d5249afae001ced1f5ec464f770abe1a242181f9688e22` |
| `tests/test_increment10b_db.py` | `089f74e9ee181fe7c80b509f05d132a73814d67bca8a641656a4c1a6f3fab241` |
| `tests/test_increment16c8a_db.py` | `eb9ccefa7383e19126443209ad151bce0529e281b3b780dc58f0d9a9f6dfc97f` |
| `tests/test_index.py` | `2ab17768b1ea6a187995a3a0a3afc13914c419a32b521216e0b58adbe5917baa` |
| `tests/test_logged.py` | `3e07d326fa41b210b54271c49d769cdc263a6bc2aa2557e246edaba766861bd5` |
| `tests/test_recovery_log.py` | `271333ab7b60d480df98a41f45b32300c976cab2d561b4d8424367a12ddb6e30` |
| `tests/test_session_capture.py` | `a44d401a9e410bc7999ab170cba2a06c2a3be796dae1e7f6783dd2605e4a6555` |
| `tests/README.md` | `dd75a0f162380eb9f234a75730f00df2303f5c0823ae943f21eb8165d89277f9` |
