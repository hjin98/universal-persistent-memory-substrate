# UPMS Gate B R13 r12 · Part B round 7

23 December 2026 · SSDP 7.2.1 · D4 fixture evidence. Scope follows the PB6 review and its disposition. [PB6 review](UPMS_Gate_B_R13_r12_PB6_Claude_Review_2026-12-23.md) · [Disposition](UPMS_Gate_B_R13_r12_PB6_Review_Disposition_2026-12-23.md)

## F-PB6-01 · Interrupted stop

`stop_cluster` treats `KeyboardInterrupt` as a failed stop, retains the interrupt as the cause of `b3_scratch_failed_stop`, and adds `PostgreSQL stop wait interrupted (KeyboardInterrupt)` to the first error. I put the catch in the shared stop method after reading all three callers. Anchor restore re-raises its original restore error. Verifier stage creation re-raises its original stage error. The postmaster birth socket check re-raises its original socket mismatch and records the sockets scope. In all three, the interrupted-stop note is available on the exception the caller receives. Restore and stage creation pass the failed stop into fault recording, where it is a later note when the first fault already owns the row.

The existing WAL attribution test injects the interrupt at the polling pause after an anchor quota fault. It checks that the original quota error is raised with the note, the failed stop has the same interrupt as cause, exactly one row covers lines 106–108, the holder has no stop proof, and a later write phase is refused.

## F-PB6-03 · Guards and controls

I extended six existing tests. Each row gives the passing control and the single edit challenged. The stop deadline is 420 seconds. The test rejects a deadline below the derived 412 seconds, which allows 2,816 MiB at an assumed 8 MiB/s plus 60 seconds.

| Passing control in `tests.test_gateb_b3_glue` | Single edit challenged |
|---|---|
| `test_T14_stopped_control_refuses_without_displacing_the_first_ledger_row` keeps a verifier quota on lines 109–111 when a later stopped-control mismatch is returned | `defer-helper` puts the mismatch in the first row. `defer-holder` drops the deferred reply and loses the row. |
| `test_T14_wal_attribution_uses_the_full_stopped_limit` keeps a sockets quota on the sockets scope with no line even when anchor WAL crossed | `socket-wal` tries to assign 107 to the sockets hit and loses the row. |
| `test_T14_temp_limit_is_recorded_only_for_scratch_clusters` keeps a temporary-limit hit on 108 when stop sampling finds an anchor WAL overrun | `temp-wal` replaces line 108 with 107. |
| `test_T14_postmaster_drains_pinned_server_diagnostics_before_classification` keeps the first temporary-limit signal when later quota text appears | `temp-order` lets the later text replace it. |
| `test_scoped_launch_rows_keep_cwd_and_probes_need_no_socket` checks `lc_messages=C` on the actual launch arguments | `lc-messages` drops the setting. |
| `test_T14_stop_waits_for_a_checkpoint_and_skips_an_unstarted_or_proved_stop` asserts the derived lower bound | `bound60` sets the deadline to 60 seconds. |
| The interrupted-stop case in the WAL attribution test keeps the original quota error and the cause of the failed stop | `interrupt` lets the interrupt escape. `cause` discards the cause. |

## Runs, findings and limits

| Complete final run | Passed | Skipped | Log |
|---|---:|---:|---|
| `tests.test_gateb_b3_glue` | 145 | 0 | `pb7-final-glue.log` |
| `tests.test_gateb_b3_capacity` | 9 | 0 | `pb7-final-capacity.log` |
| Focused controls | 6 | 0 | `pb7-mut-controls.log` |

All nine mutants failed at the intended case. Each selected one outer test with zero skips. The locale edit failed all three launch subcases. `pb7-mut-edits.log` gives the exact edits, selectors and digests. The individual logs are named `pb7-mut-<edit>.log`.

All 14 owner-tool pins matched. The changed files are outside the pinned set. `pb7-pins.log` records the static check. The first batch reserved slots for three top-level runners and overlooked their nested test interpreters, so it could exceed three. `pb7-batch.log` records the corrected reservation of at most three interpreter slots, including nested runners. The runs used `nice -n 19`, a private short scratch path, the supplied PostgreSQL builds, Unix sockets and the fixture STUB.

I produced and reviewed T14 fixture evidence. I examined the stop callers, exact rows, the holder refusal, the exception cause, the listed guard controls, both complete modules and the owner pins. The material findings are the interrupt gap, the guard gaps and the preliminary verifier setup error described below. No agents ran. Quota and interrupt inputs were injected. The interrupt case used the polling pause with the helper available. In-flight replies, repeated or terminal-wide interrupts, installed routes, real quota and mount behavior, busy-disk timing and crash durability lie outside this evidence. A lost helper can leave recording unproved. An unattributed WAL crash still maps to lines 106–108. T15 owns real quota and busy-disk qualification.

I ran two PB7 test versions on the same product patch, followed by nine independent one-edit mutants of final PB7. The first glue and focused runs each had one failure because an extra verifier case used an error that never entered the stop path. I kept the verifier quota-first case and moved interrupt injection from the stop-method boundary to the polling pause. The preliminary runs had 144 glue passes and one failure, 9 capacity passes, and 5 control passes and one failure, with zero skips. The selection criteria were exact first rows, refusal of a later phase, retained cause, and a guard-specific failure against each passing control. The preliminary logs are `pb7-first-final-glue.log`, `pb7-first-final-capacity.log` and `pb7-first-mut-controls.log`.

## SHA-256

| File | PB6 | PB7 |
|---|---|---|
| `src/upms/gateb_b3_helper.py` | `2f6a08f11a7d56e99770c10eddbf986aeae8e0077b333608042812cfcf6dd175` | `00a0d949ab7914b3678417e3e65a32a2afd09c5b82b1e0683a1253542578846b` |
| `tests/test_gateb_b3_glue.py` | `aa644b46c9faf9e15c843f37ca1dcd16e61b7d8b6f6b29801dfff0d131c79823` | `989944a493a5cb3ae2dc08d0333dcafaa02cf61d616b87d9c9e9c374c417c222` |

This is a new report. Its digest is in `pb7-hashes.log`.
