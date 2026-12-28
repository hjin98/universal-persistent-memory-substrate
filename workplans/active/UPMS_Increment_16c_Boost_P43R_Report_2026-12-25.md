# UPMS increment 16c, piece P43R: repairs after the outside review of P43

25 December 2026. Written by the implementer (Claude). This is a report, not an acceptance. An author cannot accept its own text or code, and a review by the same model family is not independent.

Basis: the tree `boost/F65` (P43 is in it). Governing texts: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13. No contract, schema or migration changed. No contract change was needed.

## 1. The findings, judged and repaired

| Finding | Judgement | Repair |
|---|---|---|
| F-GP43-01 | Right | The log keeps the entry whose local append is uncertain, not only a flag. `pending_position` looks at it in memory. A call with the same request identity is refused as pending; other requests go on (RL-1 (a)). |
| F-GP43-02 | Right | The three places now answer `recovery_log_unavailable{pending, request_id}`. A repeat goes on with the parts that are there. |
| F-GP43-03 | Right, for the reference only | The reference now measures the normalized text and trims only white space and punctuation. It still has its own code. |
| F-GP43-04 | Right | `lifecycle._copy_spans` copies `language_corrected`. |
| F-GP43-05 | Right | The cheap checks are added (section 3). The rest is open (section 6). |
| F-GP43-06 | Wrong | No repair. A test and a mutant show that the rescan happens. |

**F-GP43-01.** No disk work is done under the commit lock; a test checks this for `sync`, `frames` and `raw`. After a pending refusal, `Committer.commit` settles the log outside the lock and tries once more, so a healed disk does not leave the caller refused. `known` settles first too. The callers I looked at are `Committer._commit`, `LoggedOperations.known`, `_pending_for` and `daemon.op_backup_config_set`.

I found one more path myself. A checkpoint had its own way to the commit in `capture.py` and passed by the new step. Its identity was safe, but its refusal had no request identity and stayed after the disk healed. The separate branch built the same binding as `commit` does, so I removed it. This change does not touch the publication code of `capture.py`, which belongs to P42.

**F-GP43-02.** An attempt is now remembered from its first part until its operation entry exists. The place of a part is noted before it is written. On a repeat, the last place is checked: if it does not hold this part, it is dropped. If no part is there, the request starts afresh.

What remains:

- A restart forgets the attempt. Parts written before it have no operation entry and stay in the log. This was so before.
- A request that is never repeated leaves its parts, and its attempt stays in memory until the restart.
- The cost is log space, at most the size of that one operation. Restore ignores such parts.

**F-GP43-03.** In 60,000 random atoms the product had no false certainty, before or after. The reference disagreed with it on 1,778 cases before (half-width kana with a mark, ß, ﬁ, İ, U+001C to U+001F) and on none after. A test now gives explicit expected values for both sides. The helper for normalization is the one that the reference already used for its tokens, moved out of that function.

**F-GP43-04.** Other writers of spans: capture and replacement text write new text; the tag correction sets the mark; archive restore copies whole tables; replay runs the same `_copy_spans`; a rendering is a new record with its own text. None of them loses the mark. **Remaining:** a redacted copy made before this repair still lacks the mark. Repairing it needs a migration, which was not allowed.

**F-GP43-06.** The review says that `with_coverage` changes the status before the test for `pruned`. In the code, `index._evaluate` tests the status of the part first and rewrites it afterwards. The new mutant `p43r_open_segment_not_rescanned` puts the two in the order that the review describes, and then the rescan is lost.

## 2. Stale tests found after the socket run of F65

I confirm the coordinator's reading: the raw `OSError` was a stale expectation. D4 §6.2 with Amendment 13 requires the pending answer. I searched for `OSError`, `CopyUnavailable` and dropped connections. Three tests had the same stale expectation:

1. `test_replica`, `test_RL1e_f_g_i_startup_decides_after_each_interruption` (point `None`), the one that was named.
2. `test_increment16c6c_db.RoundThreeReplica.test_RL1_RETRY1_restores_each_interrupted_correction_and_deletion` (case `write_reported_failed`).
3. `test_increment16c6c_db.RoundThreeArchiveProcesses.test_BK9_archive_real_daemon_crash_to_restore_matrix` (window `reported_failure`). Here the error had closed the connection, and the test expected `ConnectionError`.

All three now require the error, `pending` and the request identity. The checks after that are unchanged.

**The other eleven failures of the RETRY-1 test are consequences, not a fault of `settle`.** I did not assume this. A temporary probe, not kept in the tree, put only the log-copy endpoint on loopback TCP. The rest was real: the product code, a physical standby, the archive and the restores. With the corrected expectation all 16 cases pass, on P43R and also on the unchanged code of F65. No `PositionConflict`, no differing copies and no shifted position appeared. The reason: the case with the wrong expectation stopped with its entry open and without the restart that decides it, and the later cases built on that log.

With the same probe the whole module `test_replica` passes (73 tests, test 1 among them). Two re-anchored mutants fail at their intended assertions: `c16c5_parts_offsite_lag` ("CopyUnavailable not raised") and P43's `c15a_operation_without_remote_ack` (the first copy no longer precedes the change).

The probe does not cover the Unix socket itself: its bind, its peer check and its stale file. **Test 3 needs a real daemon process and could not be run in any form.** Please run all three after the merge.

The other matches are right as they are. They use the log, a target or the object store directly, inject the error outside the log, or kill the process.

## 3. Evidence added (F-GP43-05)

- RL-1 (i): a torn local frame; a restart after an uncertain append; another call with the same request identity; an operation in parts that fails at each stage; a `disposition` that cannot be written.
- W-58: `成，然后` and `成，这样`; both script evidences of `络續部署`; absence when nothing is there to search; the postings skip for a term, a phrase and an `OR` with a hit, without reading a skipped text. `NOT 部署` is checked as open, but it reads the text, so there is no such check for it.
- T02 (b): the stored request digest is compared.

## 4. The two questions and the size

- **Hint:** unchanged, as decided.
- **`preview_changed` in RETRY-1 (e):** unchanged. By answer 5 of the review, a caller without the right gets the same shape for a fresh attempt, so it learns nothing. A change in one place only would create a difference. One effect to know: a fresh attempt stores its void result, so that request identity is used up.
- **Size:** I took the simplification in `index.py`. `_exact` is two-valued again; `confirm` asks `_open` first. The mutant `p43_missed_fragment_under_not_is_a_hit` has a new form for this.

Product code: 90 lines added, 61 removed (net +29) in seven files. Most of the growth is in `recovery_log.py` and `logged.py`.

## 5. Runs

Niceness 19, over TCP, planned as two test processes. **The limit was exceeded twice:** the probe of section 2 (17 s) and one comparison with F65 (34 s) each ran as a third process.

| Run | Result |
|---|---|
| New tests on F65's code | All fail, as they must, except the one for F-GP43-06, which passes there because that finding is wrong. The `NOT`, `OR` and mixed-atom checks of F-GP43-05 also pass on F65: they add evidence, not a repair |
| Mutants, prefix `p43r_` (17) and `p43_` (26) | All fail in their named tests; also `c16c5_r1_duplicate_outage_parts` |
| Anchor check | 3168 definitions, 0 invalid |
| `test_logged`, `test_recovery_log`, `test_increment16c5_db`, `test_increment16c5_round1` | 84 tests, 6 skipped; only the BK5 test below fails |
| The same with `test_committer`, `test_capture`, `test_restore`, `test_contained_restore_db` | 191 tests, 6 skipped; only the BK5 test and the four capture tests below fail. This run started before the last two small edits (the wrap of the part check, the checkpoint path) |
| `test_index`, `test_index_e2`, `test_increment16c8a_db`, `test_increment16c6b_db`, `test_lifecycle`, `test_replica` | 233 tests, 44 skipped; 1 error, a test that needs the socket |
| `test_increment16c6c_db`, `test_search_waiting_db`, `test_increment11a_db`, `test_save_work_db` | 264 tests, 33 skipped; 2 errors, tests that need the socket |
| `test_capture`, `test_session_capture`, `test_increment16c6a_db`, `test_increment16c8a`, `test_deletion` | 218 tests, 1 skipped; the four capture tests below, and `test_T56_a_gap_*`, which passes when its class runs alone (9 tests). It has a time limit of 0.2 s and failed under load in P43 too |
| Probe with the log copy on loopback TCP | RETRY-1 test, all of `test_replica` (73) and the three tests that stop at the socket pass |

**One failing test is not from this piece:** `test_increment16c5_db.CopyClosures.test_BK5_undecided_and_legacy_unknown_survive_replay_and_failed_removal` fails in both subtests ("OSError not raised"), on F65 in the same way. `backup._apply_policy` now verifies the surviving copy before it removes an older one. The mock target of the test cannot be verified, so nothing is removed and the injected error is never reached. `backup.py` belongs to P41, so I changed neither the code nor the test. It needs P41's owner.

**Four more are not from this piece:** in `test_capture.CaptureRepairs`, `test_f04_replay_completes_an_unpublished_payload`, `test_f04_unrecoverable_payload_is_not_acknowledged`, `test_i4_03_full_quota_replay_still_publishes` and `test_i4_04_retry_establishes_durability_not_just_readability`. They expect a raw `OSError`; the publication in `capture.py` (P42) now answers `payload_unavailable{reason: payload_io}`. They fail on F65 in the same way. This is no logged call, so I left the tests and name them here. They look stale, but P42's owner should say so.

## 6. Open

- **To run with Unix sockets after the merge:**
  - the three tests of section 2 (the third has not run at all);
  - `test_increment16c8a_db.RetiredNamesMirror.test_S6_offsite_authenticated_log_excludes_names_from_purged_frame` and `test_increment16c6c_db.RoundTwoMirror` (2 tests). They do not skip here, they stop at the socket. They pass with the probe;
  - the other skipped classes of `test_replica`, `test_increment16c5_db`, `test_increment16c5_round1`, `test_increment16c6c_db` and `test_increment16c8a_db`;
  - the socket tests in `test_index` and `test_lifecycle`.
- W-58: resuming an earlier job with another label or generation; the warning of a restore without its payload.
- X22 with fences and release checks; RL-1 (d) and (j); X10 V4.
- Redacted copies made before this repair (F-GP43-04).
- The whole suite was not run on this tree.

## 7. Changed files

| File | SHA-256 |
|---|---|
| `src/upms/capture.py` | `10f450e748ca09ab51e0ae44d96581c622f32ca16090e8f261bbd3ea6879b4d3` |
| `src/upms/committer.py` | `d14110da1948fffdd0752da27868298f450cecae1df6ff4f73671936da5962f9` |
| `src/upms/index.py` | `b09d2b203241c1d3e2622d19d55abd081165937fbe42d705bfa79eea0f749f01` |
| `src/upms/index_reference.py` | `6ff08a31df8ba9af7c222903e4b0a062d119244bb0fa98ed4b549dd6ea479957` |
| `src/upms/lifecycle.py` | `b7643a729434094262f1332babd92b7a647a666cf80c94663229ba739a6b994a` |
| `src/upms/logged.py` | `63001c096c97637d5df50380ee683841a226f1e1dcd507e34969f6f2038fe8c4` |
| `src/upms/README.md` | `118d7625e92761542942e37a4f84847babcbd14f138c2a05a43ed16b986d65ed` |
| `src/upms/recovery_log.py` | `247933ff68ff5c4392abfe851888e47785acd1c23aeb25506f79c1d2926a026a` |
| `tests/README.md` | `38e0f30239f95de2d36c3c64edc81bfb2a389c1ee8c4e50eb196c89e616474b3` |
| `tests/review_mutants.py` | `f199201e667c68b9c29c7cd5d01b5998dee914779058532fc473cf4fc4d6fb66` |
| `tests/test_increment16c6c_db.py` | `7e34684c4f5adffae330d75e80dad5b9ada89949283076f90486b0e171e5cd32` |
| `tests/test_increment16c8a_db.py` | `1419d6f28bddcbcc85e7b30489a89fdcbadb78be6c462487cf6357ca46220767` |
| `tests/test_index.py` | `5fc4a8271f3f62942e70f0d39538fc01954e1ade8933a4e5bad8f560722c3a8c` |
| `tests/test_lifecycle.py` | `21042ec546f8481295db3f0e5287cb2745b451d6eb7f39d5c30f3b920b195023` |
| `tests/test_logged.py` | `777f5be4c16104b1dfaae298e2b04fe56572b1539aff5fd3e23cb41f845bd58b` |
| `tests/test_replica.py` | `415813d20dc1ee4abe8c99d7d123a3a853359702f657d77c26ce0d4b705de9e0` |
| `tests/test_restore.py` | `421352e7fb760515ea55d28b34460c899e851f4a9736195368ecfd9d7bcb0b87` |
