# UPMS P35T implementation report · 26 December 2026

SSDP 7.2.1 · D4 0.85 and evidence 1.89 with their ratified amendments. Base: F102. These are the last points of the gate after a restore, after Gemini's review F-GP35S-01 to -09. No contract change and no schema step. Independent review and owner acceptance are pending.

## Findings

| Finding | Judgement | What changed, or the answer |
| --- | --- | --- |
| -01, first part | Right. | `capture_turn` first checks who asks and what is asked, then the state of the secondary. The checks are those that need no database: the adapter, the arguments, the text, the role, the marks, the declarations and the frame. |
| -01, second part | Not a defect. | `release.account` already turns every failure of such an entry into `release_unavailable`. This is the rule of D4 §13.1 (Amendment 14): "if the required release record or size-only accounting entry cannot commit, send only `release_unavailable`". A new test stops the standby, leaves the old observation in place and gets that answer. The code that gives it did not change. |
| -02 | Right. | One place: the start now also goes on after an `OSError` or `ObjectUnavailable`, as every later round does. The gate stays closed with `replacement_standby_required`. A later round opens it. |
| -03 | Right, left as a limit. | It does not fall out of a simpler flow. The first look is needed whenever the round ends early. Without it, a refusal would have no reason during a long read of the mirror. |
| -04 | Right. | Each outage is counted. A check compares the count from its beginning, not the clock. |
| -05 | Right. | A missing log entry no longer hides the error of the log. |
| -06 | A limit. | See "Limits". |
| -07 | Right. | A search page with a kept reason but no mark of its window is refused, too. |
| -08 | Right. | See "Tests of W-39". |
| -09 | Right. | The code of a kit is used up when a repeat finds its change committed. The docstring of `upgrade_child.py` says step 47. The missing row in the table of §5.4 is a point for the D4 owner. |

## Tests of W-39

- **The cut before the entry.** The log copy is out and one correction is pending. A long correction needs its parts at the copy first, so it gets no entry. Its answer is `recovery_log_unavailable` without `pending` and `request_id`, and the log is unchanged. The test lowers the limit for a long entry, so that a short text counts as long.
- **The real handlers.** `status`, `hostcheck`, `backup_status` and both forms of `backup_inventory` now run behind the closed gate. `backup_config_set` did so already, in the test of the disable.
- **The walk.** `TerminalPromotion` has a real restore and the real socket, but ends with a disable. The new class `TerminalReplacement` attaches a new standby to the restored server, starts `upmsd` with it and expects search, capture and correction to be served. Then the log copy goes, and a correction is pending. **This test has never run.** The sandbox has no Unix sockets. A failure at its first run can be a mistake in the test.

## Limits

These add to the limits in the P35S report.

- To its limit 2: a single file that the mirror loses between the look and the opening is not seen. Only the mirror as a whole is checked again.
- To its limit 3: the identity of the replacement leaves out `user`, `sslmode`, `service` and `target_session_attrs`.
- The code of a kit stays usable until the owner repeats a change whose decision was lost. Another change in the same session could use it before that.
- The session of a turn is not among the checks that come first. An unknown session gets `release_unavailable` behind the closed gate, in every state of the secondary. I read this in the code and did not test it.

## Runs

All runs were in the sandbox, over TCP. The logs are in `DEV/logs/boost/P35T`.

- Passed: `test_restore_assembly` (63 tests, 33 skipped), `test_increment16c5_round1` (17, 2 skipped), `test_logged` (36), `test_session_capture` (55, 1 skipped), `test_replica` (84, 45 skipped).
- `test_increment16c6a_db`: 84 tests, one error, in my own new case for -07. I corrected the case and its test passed. The other 83 were not repeated.
- `test_deletion`: 71 tests, one fails: `test_p42r_the_status_shows_what_the_mirror_task_saw_last_and_when`. It expects a time in the text `nothing acknowledged`. It fails in the same way on F102, and in the lead's run f102a a test of `test_replica` fails on the same assertion. This failure hides the rest of the test, which uses the code of -04. I ran it in a private copy without that one line, and the rest passed.
- `test_increment16c6c_db` (85) and `test_increment16c8a_db` (45): three errors, all because the log copy's Unix socket cannot be made here.
- `test_replica` skips the new test for the code of a kit in the sandbox. I ran its classes `ReplicaMirrorCases` and `ReplicaCases` privately with the log copy as a file. Of 36 tests 33 passed, the new one among them. Three did not, because they change or watch the socket client itself: `test_W66_W67_live_capture_cuts…`, `test_p42r4_inflight_log…`, `test_RL1f_g_each_copy…`.

For the lead, outside the sandbox:

- `test_restore_assembly`, above all `TerminalReplacement` (new, never run) and `TerminalPromotion`;
- `test_replica`, above all `test_145_a_code_is_used_up_when_the_decision_of_its_change_comes_late` and the three tests named above;
- `test_increment16c6c_db` (`RoundTwoMirror`), `test_increment16c8a_db` (`RetiredNamesMirror`), and `test_increment16c5_round1`.

## Mutants

Eight with the prefix `p35t_`: `state_before_the_caller`, `turn_checked_late`, `mirror_stops_the_start`, `outage_by_the_clock`, `pair_without_an_entry`, `late_decision_keeps_the_code`, `missing_entry_hides_the_failure`, `reason_without_its_window`. Each fails at an assertion of its test. Four older ones got new anchors, ran and fail: `p35s_older_search_token_continued`, `p47i_kit_code_is_used_twice`, `c15a_r1_disabled_startup_ignores_kms_failure`, `c16c6c_r3_w11_invent_capture_request_id`. `p35s_outage_ignored` and `p35s_agent_unaccounted` still fail, too. The mutants of the kit's code and `c15a_r1` ran with the log copy as a file. `--check-anchors`: 3656 definitions, none invalid.

## The four questions

- **Findings.** No SERIOUS CHALLENGE. (a) The failing assertion about `nothing acknowledged` above is outside this piece. (b) The row of §5.4 and F-B46-06 (no word for a silent standby) stay open for the D4 owner.
- **Realized results.** Synthetic tests and mutants only. Examined: what "Runs" and "Mutants" name. Not examined: everything that needs Unix sockets, above all `TerminalReplacement`; real services; a real step of the clock (the test moves the recorded time); a large mirror; the full suite.
- **Variants.** One design. For -03 I considered one look at the end of the round and did not build it. Three of my new tests were corrected after a run: the cut before the entry first used a short correction, which does get an entry; a stand-in for the mirror's check lacked its arguments; the case for -07 also removed a field that `get_context` needs. Two more now fail by an assertion instead of an error. No product behaviour was chosen by a test result.
- **Tensions.** I relied on no accepted D1 or D2 text for a consequential judgment, so I made no search.

## Changed files, SHA-256

Net product lines against F102: +15 (`capture.py` 4, `daemon.py` 10, `restore.py` 1, `search.py` 0).

- `src/upms/capture.py` `ef66cb81d3a010c43c393ad5abb9ac80bf3370470c462090d270bef6745c2789`
- `src/upms/daemon.py` `5b0eebc4e006ab239e47f5543b031ea508ec2361ec3773c31aae01b0aadee53f`
- `src/upms/restore.py` `ad85e6fa6d45dc864f5b7467bfa4de8b43a65f9c3827fd5560e49512fd7e10b8`
- `src/upms/search.py` `18bcd5b6118cfe31f7445b7ae46e01c6b7e698c6f84ba4ead83ef11b274e6ed6`
- `tests/README.md` `33af2eee9e869a33ab60a13e69d7628ee47489e0b058ad515dbc62e1aab41dac`
- `tests/review_mutants.py` `242f22aaea9c02d7b95819fead050b0566b5ef7bef55aecd53c45c64a133473b`
- `tests/test_increment16c5_round1.py` `be6ff263925919cfdf7f488f6a11ffdcfb1560c414fef2ff3056ba431a35cbc8`
- `tests/test_increment16c6a_db.py` `84dc430bd6c2743a5a38257e609b10c6d1881dcf8afa7e6e0e5a56f9987d3bf9`
- `tests/test_replica.py` `18ec617d54f98b7597d5c3171c1baef51f487b8485f9b36fbf1396baf4be7ef5`
- `tests/test_restore_assembly.py` `6cc18dc85fb75a8c8c66db95315069c30cf0c6e9613cac7115d332fd6be3f384`
- `tests/upgrade_child.py` `43cdaf6c0dc1cb4ee3907d0d5b200d79a7be9f8ebf5520d17186d96d84e2d72b`
