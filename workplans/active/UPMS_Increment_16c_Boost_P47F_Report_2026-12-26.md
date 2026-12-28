# UPMS Increment 16c Boost P47F

26 December 2026 · SSDP 7.2.1 · D4 implementation candidate on F97

D-226 binds Amendment 14 draft 11 at `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410`. The P47E Claude review has SHA-256 `493e884335dec12987bb8d84641e1b2b0a8d3ce886417c4e834d9bf081c6cb71`.

## Findings and changes

- **F-RP47E-01.** F97 selected `pending` before the barrier committed and accounted it after commit while an earlier sender was still sending. The size-only transaction now rechecks the canonical row for that binding. If it sees the commit, it rolls back and checks the original fence outside the transaction. After clearance it selects the reply again, including delivery of a decision that became durable meanwhile. The tests cover a held commit, ordinary timing and clearance with a durable decision. The deadline case verifies exact wire fields and one accounting entry per reply.
- **F-RP47E-02 and -04.** A committed restore child could miss its deadline behind an unrelated worker. The retry now locates the child by the principal and request reference derived from the decided resolution and observes its authenticated entry and fence on a separate connection before either lock. The tests hold both locks with an idle child, withdraw the operation right during the fence check, and hold a resumed child before its own resolution. Removing the second authority check or the child's working marker breaks the corresponding check.
- **F-RP47E-03.** Both controls fall under §13.1. Section 14.3 directs operation replies there, and its size-only rule covers responses without memory content. `backup_config_set` and `restore_review` now account typed refusals after owner reauthentication and retain the bare wire format. The tests check the row, accounting failure, argument refusal and failed reauthentication. The native backup fixture also checks an accounted `pending` reply. Standby loss and replay lag that also block accounting now give bare `release_unavailable`. The restore-review accounting fixture injects the typed dependency fault at the review boundary.
- **Answer e.** F97 let an `OSError` escape from the payload recovery on replica disable. The owner now gets `payload_unavailable` with `reason: payload_io` through the existing payload wrapper. Actual log failures retain their own typing. The purge comment now describes the dropped failed batch and queued unreached batches.

The change adds 44 net product lines, nine above the estimate. The reply path explicitly rolls back accounting, waits outside it and re-enters normal authorization and reply selection. In the shared `daemon.py`, changes are limited to the two owner handlers, the refusal boundary and the payload recovery call. The F97 log-reader repairs passed their RequestBoundary checks.

## Runs and limits

| Log | Result |
| --- | --- |
| `p47f-f97-final.log`, `p47f-f97-child.log` | F97 reproduced stale `pending`, missing owner accounting, raw payload I/O and the idle child's lock wait. The authority control passed. |
| `p47f-main-final.log` | 51 passed across `test_p47` and F97's RequestBoundary. |
| `p47f-focused-final.log`, `p47f-replica-final.log` | 14 and 5 passed, including restore child and archive-prefix replay, native accounting failure, owner disable and live W-66/W-67 cuts. |
| `p47f-reply-final.log` | 14 passed after the final reply simplification. Includes owner reauthentication, exact refusal replay and RequestBoundary. |
| `p47f-mutants-reply.log`, `p47f-mutants-native.log`, `p47f-mutants-final.log` | Eight new and two reused faults killed by their intended tests, with three faults repeated after the final edits. |
| `p47f-anchors.log` | 3,570 definitions, zero invalid anchors. |

Runs used native Unix sockets and `nice -n 19`, with at most two test processes. The fixture sentinel found zero real-host probes and zero logged payloads. The legacy resumed-child deadline mutant was outside this round's executed mutant set. The new pre-lock test covers a child whose canonical commit is already visible. Exhaustive W-66/W-67 outage and kill permutations, production service custody, and response timing on large restored logs remain open. The earlier D4 question about when an operation kind “can change” a deletion remains with D4.

I produced, ran and reviewed realized synthetic wire replies, canonical rows, authenticated log decisions and mutant results. The material findings, including the observed tool results, are above. No agents contributed. The null envelope includes real owner data and services, production timing and load, and retrieval qualification.

I evaluated F97, three interim P47F states and the final candidate, for five functional states in one lineage. The interim runs successively exercised fence reaccounting, explicit phase reselection, and the early child and post-reauthentication owner boundaries. The ten single-fault variants descend from those P47F states, with thirteen mutant runs. Selection used synthetic development fixtures.

I searched D1 1.22 F-46 and F-53, D2 1.18 §§9.4 and 10.5, their ratification and review records, and the semantic history. The carried editorial findings were F-D122-01 and F-D207-R3-01. F-D205-R3-01 and F-D205-R4-01 closed at the text level, and D-208 answered SC-D205-R3-01 for comparative qualification while preserving the study prerequisites. I found no new material tension against accepted D1 or D2. Hosted issues, private owner records and realized retrieval effects were outside reach.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/daemon.py` | `35d1493dadb9a22e9a8ee270822c167a3e0ab184ee1b22d615a5705e18cdf731` |
| `src/upms/delivery.py` | `a77a8383d2a47e5351a15195f55bc59d4dfa7cc3160c03b30216c206dbbbcedc` |
| `src/upms/logged.py` | `6a2ef3f3d4b4d0ea6ad250abb340087328bf511a1ba3994eb424471ad74d04dc` |
| `src/upms/purge.py` | `9c340f76568a60e0687ea80619885d79a9ca00d21ac2dd2353f67b97500bc8b1` |
| `src/upms/release.py` | `9798042feb1cefb3a0cfc2d0e7f1b89b2051d873e20900618d4aca4452e9524a` |
| `src/upms/restore.py` | `d78dab7a95905688046f2d7170dc4b6a9a0c8026c1a8af16e2923ed79cf7d987` |
| `tests/review_mutants.py` | `6e34b3cdf2901d7e94a2fe89f54331a84dea4c180f62fd27d458868c9f692826` |
| `tests/test_increment16c5_round1.py` | `cbd96f4f1fe8b396dd5ed09fa223c22d03f28647a32adc22328fa6b8d4a0021d` |
| `tests/test_p47.py` | `6b7b7987786857f30251aefdf2601e74024258ab42c92cfbb37b6081c88b3c6c` |
| `tests/test_replica.py` | `f71b42465e1462e6d55257c335fa2711e56c7aef9c96719ff1b964895c41be88` |
