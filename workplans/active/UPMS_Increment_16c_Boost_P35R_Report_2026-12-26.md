# UPMS P35R implementation report · 26 December 2026

SSDP 7.2.1 · D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20. Base: the merged state F80. This is the first part of the repair after Codex's review of P35 (NO-PASS). The gate after a restore (F-B42-01 to -04, -12 and most of -08) is not in it. No schema change and no contract change. Independent review and owner acceptance are pending.

## Findings and repairs

| Finding | Judgment | What changed |
| --- | --- | --- |
| F-B42-05, another reason on the next page | Right, and wider than reported. A closed list turned every reason that it did not know into `query_vector_unavailable`. Two reachable kinds were missing: `processor_ineligible`, and the bare code of a refusal that names no reason, such as `processing_deferred`. `search` had the second one too. | The list is gone. The token carries the reason as it is, alone or beside the causes per scope. |
| F-B42-06, tokens of the older form | Right. Without `v` such a token looks like that of a window with a vector. | A token that has `g` is refused with `position_unsatisfied{reason: token}`, as any token that cannot be continued. The code that read `g` is gone. |
| F-B42-07, W-41 | Right. The kill test counted all segments of the tenant, and a second lane could publish one meanwhile. | A new test with the product's own supervisor, worker, lease and daemon. The kill test follows the interrupted attempt by its row. |
| F-B42-08, the fixture only | Right. | The bare instance has the lock and the history that `_record_mirror` uses. |
| F-B42-09, the line on stderr | Right. The guard ends silently on purpose (F-GP39-07). | The one outdated assertion is gone. The exit status, the kept lease and its release after the exit are still checked. |
| F-B42-10, the X21 fixture | Right. The merged state was already better than F73. | Tier A is built in the fixture, so the page need not name the scope as unbuilt. Every assertion stays. |
| F-B42-11, the unused mock | Right. | Gone. |
| The coordinator's run of F84: `Restarts.test_F_M_01_the_pause_grows_…` ends with 1 | The test was wrong, not the product. Since P33R2 the supervisor gives `serve` a third argument, `since`. The child program of this test took two, so each child ended with 1. | The child takes whatever it is given. The test and `LastingWorker` pass with the worker of F80 and with that of F84. |

## What is now checked

- **One reason per window.** `WindowReasons.test_W43_every_page_of_a_window_gives_the_reason_of_its_first` compares the whole retrieval coverage and its line of text on two pages. It takes a checkpoint that may not be embedded, before and after tier A is built (both forms of the mark), and two reasons of the query itself, in `get_context` and in `search`. On F80 it fails in four places.
- **An older token.** The same test makes a token of the older form and wants the refusal.
- **A lease that ends.** `LastingWorker.test_W41_the_work_of_a_worker_whose_lease_ended_is_given_out_after_its_exit_and_finished`. The worker holds the target's text. Its clock passes the lease's deadline. The next use of the lease is refused, and the process ends itself with 124. This happens twice to the same work. Each time the daemon gives the work out, the test asks first whether the earlier holders have exited. A third process finishes the work.
- **A kill.** The test names the attempt that the killed process held. Afterwards both lane processes are gone and no published part holds the target. The next start publishes another part with it. The old attempt can then be settled, as aborted.

## Limits and open points

1. The clock of the worker is moved by the test. The clocks of the daemon and of the supervisor are real. In a real expiry the watch thread ends the process first, so nobody gets to a next use. The test shows the refusal by asking the held lease itself.
2. After a kill the row of the dead attempt stays `sending` until something settles it. The work goes on without that. I did not judge whether an earlier settling is wanted.
3. An older token from a page that had shown no hit has neither `g` nor `v`. It is still continued, and can meet a new inference. No installation is in use, and a token lives one hour, so I added nothing for it.
4. A `get_context` window past the first still says `first_window_only`, without the finer words of `search`. This was open in P35 and stays open.
5. The test that ends a worker at a barrier (`LastingWorker.test_F_M_01_…`) is unchanged but for how it reads the process number.
6. The anchor of `p18_mark_grows_with_damage` followed the changed line. Its meaning is the same.

## The smallest design for the gate after a restore (proposal, nothing built)

1. **One observation.** `Instance._check_replica` already makes it each second: under one generation it reads the canonical head and the log's frontier, asks `Core.status` for the standby, keys and authenticated log copy, checks the payload mirror, and repeats the generation check under the commit lock. Its last step (`observe(True)`) is the proof. Two changes make it fit: `Core.status` must not decline because `startup_replay` is set, since that flag is what the proof ends; and for this use the log must be proved to its last position, not only to what was sent.
2. **The gate opens only there.** `startup_replay = False` moves from the start of `_check_replica` to that step, for a restored instance that was not yet ready. The separate call of `Core.confirm` goes away.
3. **Kept across a restart.** One nullable column, `upms_meta.restore_state.secondary_position`: the head that was proved. It is written in the same place, before the flag is cleared. A disable writes it too, since it also ends the gate. At a start, a restored instance with an open restore and no value has the gate. With a value the ordinary start rules hold. This needs a small migration, which my rules exclude. I found no table that can say it today: `replica_resync` is keyed by the last disable, and the state column admits only its four words. Later commits prove nothing, because maintenance may commit behind the gate.
4. **What a refusal reads.** A field `Core.lacking`, set by each run of the observation: the first part that failed, in the order of A9. It starts as `log_copy_unavailable`. A refusal reads it and touches no socket, file or lock. It is at most one round old, so one second plus the bounds of the calls in that round. `Core.missing` and its `sync` for each refusal go away. An `OSError` of the copy counts as `log_copy_unavailable`.
5. **Bounds.** The primary query of the round needs a statement limit. The one for the standby exists (500 ms), but a lost reply on an open connection needs a limit on the client side.
6. **For the D4 owner.** Which reason a configured but silent or late standby gets. Until then it stays `replacement_standby_required`, marked as a reading.
7. **What the tests must show.** The log copy stops while the standby catches up: the gate stays. A restart in each state. The log copy alone fails after readiness: everything is served, also after a restart where §14.2 allows it.

## Measurements

X21, tokens left on the tightest page (two short hits, `excerpt`): F80 30, 22, 17, 55, 64 and 25 in six runs; with the change 48, 46, 37, 37, 61, 56, 45 and 43. The test fails at that precondition when nothing is left. All these runs passed. The smallest value rose from 17 to 37; a failure by chance is now less likely, not excluded.

## Runs

At most three processes, nice 19, on the final product code.

All 11 affected modules passed whole, with the number of tests: `test_worker_leases_db` 60, `test_increment11a_db` 90, `test_increment16c6a_db` 84, `test_restore_assembly` 54 (skipped=31), `test_increment11e_db` 17, `test_overview` 94, `test_increment11e_repair2_db` 11, `test_increment11e_repair3_db` 6, `test_increment11e_repair_db` 19, `test_long_text_index_db` 34 (skipped=2), `test_increment16c8c_db` 49 (skipped=2). Most skipped tests need Unix sockets and must be run outside. After its run, `test_worker_leases_db` was changed once more, in the child program of the clocked test; `Restarts` and `LastingWorker` passed again.

Anchors: 3355 mutant definitions, 0 invalid anchors.

## Mutants

The six new ones fail at an assertion: `p35r_reason_changed_alone`, `p35r_reason_changed_beside_the_scopes`, `p35r_older_token_continued`, `p35r_lease_used_after_its_end`, `p35r_deadline_ends_nothing`, `p35r_deadline_not_followed`.

The existing mutants of every changed test were run again. They fail as intended: `p11_worker_not_replaced`, `p11_worker_outlives_its_parent`, `p11_pause_does_not_grow`, `p11_pause_not_reset`, `p11_first_restart_waits`, `p12b_keys_free_before_the_exit`, `p18_mark_grows_with_damage`, `p19_ends_not_told`, `p19_reason_not_told`, `p19_ends_not_in_the_status`, `p35_standby_not_asked`, `p35_lasting_gate`, `p35_window_evaluated_again`, `p35_page_skips_rights`, `p35_pause_beyond_30_seconds`, `p35_no_pause`, and `c16c8c_reused_hub_line_costs_a_hit` in the X21 test that I changed. That last mutant passes in the other test it names, which I did not touch.

`p12b_worker_not_watched` **survived at first**. The outdated assertion had hidden this, since the test failed with or without the mutant. A worker in a job has a second way to notice the loss: the thread that waits for revocations asks the same session. The mutant now removes both ways and fails. That the watch alone ends a process is checked by `test_p29r3_a_lost_session_ends_the_process_although_the_log_is_gone_or_full`.

## The four questions

- **Findings.** Those of the table; I disagree with none. New are the wider reach of F-B42-05 and the mutant `p12b_worker_not_watched` that had shown nothing. No serious challenge to a ratified text.
- **Realized results.** Produced, ran and reviewed: software tests, mutants and token counts on synthetic data. Reviewed as well: Codex's probe outputs and the logs of F80. Null envelope: the unchanged F80 code with the new page test, and each new rule removed by a mutant. Not examined: the gate after a restore, tests that need Unix sockets, real timing of a 60 s lease, tokens over many scopes, production data.
- **Variants.** Two forms of the X21 fixture (F80's, and with tier A built), measured as above; criterion: more tokens left without a changed assertion. The lease test was changed twice after seeing it run (which tier it holds, how the attempt is named), the kill test three times, and two mutants once each, because a second exit hid their effect. These were repairs of the tests, not a choice between results.
- **Tensions.** I relied on no accepted D1 or D2 text for a consequential judgment, so I made no search.

## Changed files, SHA-256

Net product lines against F80: -4 (9 added, 13 removed).

- `src/upms/overview.py` `77e69fcd1d4f0a19e6fe5dc0309100046f91cd721eb0b3aa29cbe9bd644fecad`
- `src/upms/search.py` `d760b12fad7c6432fd369649825e57db1e706713dc996f022109f4515d91f124`
- `tests/README.md` `c82fa7bd5502dae757155f246007845b9c0d3559871b6ef29cc0997c24e28a40`
- `tests/review_mutants.py` `d6f1a67e087599abd600e5e817e68ca04563d944e0c549af5156ffacf2a48504`
- `tests/test_increment16c6a_db.py` `9595b61d45a2a890604976fab94a00145325f6584a5cfffb90a0e873422638e3`
- `tests/test_increment16c8c_db.py` `47f23a5fcf3210a92b83ea402d411ba82c68de798a48d5ccd8c405675f6e7fb7`
- `tests/test_long_text_index_db.py` `7249ce8c6936e732c02d05ea79d647806ca23058f05e369f9c66f379425b1dca`
- `tests/test_restore_assembly.py` `22c2e36ab2989e99d4af0f7d6417944abd51335c77a92ec78ba7bee7ffa946ff`
- `tests/test_worker_leases_db.py` `7c7ece77acad3cc15b8efa4c3f3f17733eceab846ae6fba9d377df57bc34d812`
