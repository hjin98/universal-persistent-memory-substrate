# UPMS P35U: review of the last repair of the gate after a restore

26 December 2026 · Claude (AI, Opus 5.6) · SSDP 7.2.1 · State reviewed: F118. Author and reviewer are of the same model family, so this review is **not independent**. It accepts nothing.

## Verdict: PASS

No must. Two limits and one wish. In the profile in force (0.60) I found no path on which the gate opens too early or stays closed for good. If the capture adapter is ever switched on, F-RP35U-01 becomes a must and has to be repaired first.

| Question | Verdict |
| --- | --- |
| 1. The six witnesses | Pass |
| 2. The newest restore | Pass; F-RP35U-01 concerns "held for ever" |
| 3. The start with an old sending right | Pass; F-RP35U-02 |
| 4. One lock | Pass |
| 5. The kit code | Pass |
| 6. The merge with P54M | Pass; F-RP35U-03 |

## Findings

**F-RP35U-01 · limit (a must once a capture adapter is configured) · Refused turns can keep the gate closed.**

- *Place:* `daemon.py`, `_check_replica`: `look()` takes the canonical head before it reads the whole mirror. The standby and `covers_cut` must then match exactly that old head.
- *Cause:* each refused `capture_turn` commits its size-only entry, which moves the head. The proof of the running round is then void.
- *Measured:* 151 texts, every part of the secondary healthy, a busy disk, rounds of about 5 to 7 s. Without turns the gate opened in the first round. With one refused turn every 1, 2 or 5 s it was still closed after 12 rounds (81 to 91 s). With one turn every 10 s it opened in the first round (one try only).
- *Expected from the code, not measured:* a larger mirror makes the round longer, so rarer turns are enough. Refusals stop writing entries once the last look is 30 s old. So one turn in about the first 30 s of each round would do.
- *Why not a must now:* A9 says "The refusals end when the secondary is repaired", and here they do not. But profile 0.60 leaves the capture adapter out (D-141), and an agent gets no session while the gate is closed. What remains are background commits, such as the deferred language detection. That work is finite, so the gate opens late, not never. The owner's direct refusals write no entry.
- *Origin:* not new in P35U. The Gemini review of P35S mentions background commits in its answer 3, without a finding.
- *See it:* `scratch/rp35u-probes/rp35u_rate.py`.
- *Shortest repair:* one line added and two changed. Take the head again after the mirror's look, and use it for the proof and for `covers_cut` (`scratch/rp35u-probes/F-RP35U-01-repair.diff`). In a private copy the gate then opened in the first round at one turn per 1 s and per 5 s, and the nine tests of `RestoredGate` passed. It relies on the gate admitting no new text between the two heads. The author should confirm that.

**F-RP35U-02 · limit · An unsettled send blocks the replacement of the live instance until a barrier or a restart.**

- *Place:* `restore_command.py`, `guard_archive`, which reads the open rights and does not settle them first.
- *Effect:* after a start that logged `right_unsettled`, the owner gets `restore_incomplete{outstanding_send}` although the sender is gone. Nothing is sent or lost. The author's report names this limit. I read it and did not run it.
- *Shortest repair:* call `instance.settle_exited()` before that query.

**F-RP35U-03 · wish · One planted fault names an attribute that is gone.**

- *Place:* `tests/review_mutants.py`, `p47b_assume_blocked_copy` uses `inst.restored`, which P54M removed. It can now fail only by an error, not at its assertion. The anchor check does not see that. Read, not run.
- *Shortest repair:* drop `and inst.restored` from the planted text.

## The questions

**1. Witnesses.** The probes assert the old faults, so a repaired one must now fail.

| Witness | Now |
| --- | --- |
| Late report after a clock step | The outage is counted (1, was 0) |
| Outage after the last look | The old probe still passes, but it reports the outage from the thread that holds the lock, which the product does not do. From another thread the outage is noted only after the proof is stored and the gate is open |
| A later restore with an earlier wall time | The gate is closed |
| Old sending right, mirror out | The start goes on and logs `right_unsettled`; the gate is closed |
| One kit code for two changes | `plan_invalid{kit_not_confirmed}` |
| Ended session; agent without a session | Unchanged, and right |

*The sixth.* A9 refuses "every read, capture and change of the memory" and excepts no session. §13.1 asks for an entry for such an answer; the turn has one. §5 gives no other rule. I-78 lists the case with no session to account to as one without an entry. The texts do not state the order of the checks for an ended session, so that part is a reading.

**2. The newest restore.** Tried in one history: a first restore with its proof; a second one dated a day earlier; a third one left in `loading` and dated two days earlier.
- The second closed the gate in spite of the first proof. After its own proof it opened, and a restart with the standby down did not close it again.
- The unfinished third stopped the start with `restore_incomplete`. Once its row was gone, the instance served.
- By reading: the record is written before the state becomes `open`, and a replayed record of an earlier restore gets its position before the new one. So the last record belongs to the last restore. The two queries that still use the clock read only restores that are not open, of which there is at most one.

**3. The old right.** It can stay `sending` while the gate opens. I found nothing that is sent under it: `begin_send` and `end_send` on a new connection got `replica_unavailable` behind the gate and `not_found_or_unauthorized` after it. The next correction settled it to `aborted` and was served in 0.5 s. The restore itself still requires that no older send is open before it finishes.

**4. The lock.** The order is commit lock, then mirror lock. The log's own lock may be held when the mirror lock is asked for, but nothing under the mirror lock asks for the log's lock or the commit lock (`frontier` and `generation` take none). So I see no cycle.
- An outage from another thread after the last mirror step voided the proof. A failed store of the proof left the gate closed, and the next round opened it.
- Without the mirror lock the author's test fails at its assertion.
- 60 s of rounds, status calls, corrections, captures and log outages together: no hang, slowest call 1.8 s. Most changes were refused (1 correction and 41 captures were served), so this says little about load.
- An outage that nobody has noted before the opening stays possible, as the author states.

**5. The kit code.** Refused after the change was committed, both before and after its decision, and again after a new start. By reading: the code lives only in the memory of one connection, and `backup_kit` is refused while a restore waits. A restore to an earlier point starts a new process, so no old code survives it, and the missing configuration does not matter.

**6. The merge.** The changed lines of P35U in `daemon.py` and `restore.py` are the same in F118 as in the author's tree. No product code uses `Instance.restored`. `CopyUnavailable` is an `UpmsError` and `LogError` is not, so the start goes on after the first and stops at the second. After the proof, a start with the log copy or the second key store out gives the reason of that part and no gate.

## Runs

Sandbox, PostgreSQL over TCP, the log copy as a file, at most two test processes, nice 19, on a busy host.

- `RestoredGate`: 9 tests, passed. The six witnesses, my own probes, one planted fault, and the anchor check (3790 definitions, none invalid).
- One earlier run of `RestoredGate` was cut by my own time limit of 170 s. It may have left temporary clusters in the shared temporary folder. I removed nothing there, because I cannot tell them from those of others.

## Limits

- Not run: Unix sockets, a real physical restore with two restores in its history (the rows were written by the test), a real clock step of the host, a large mirror, the full suite.
- In the measurement of F-RP35U-01 the gate was closed again in memory between the rates.

## The four questions

- **Findings.** The three above. No SERIOUS CHALLENGE.
- **Realized results.** Synthetic tests only. Examined: what "Runs" names. Not examined: what "Limits" names.
- **Variants.** Rates of refused turns: a first run with three (0, 0.25 and 1 s; closed after 15 rounds each), then five settings (none, 1, 2, 5, 10 s); all are reported here. Stress: two versions; the first is dropped, because it closed the gate again after every round. Repairs of F-RP35U-01: two; the first (accept a later head that the standby had confirmed) did not open the gate, and the second is the one proposed. The criterion was whether the gate opens.
- **D1 and D2.** No judgement here relies on them, so I did not search for recorded tensions.

## Inputs (SHA-256)

- `src/upms/daemon.py` `9ba0c170e68f0886866b174931c00195176c12b6ffc364c70cce35a533a8c126`
- `src/upms/replica.py` `5b0ab4907d66a05335b2a4a539740df9b48633d8c0fb31dc82c91923d8515853`
- `src/upms/restore.py` `bdc915a2354dea4424462890c62c6624917034a7995a548d190168ab7b3c3b56`
- `src/upms/credentials.py` `50e0e8860041087e0bc3bb7d09f8fa52023f4a5dc5b43f92e643831e74348a00`
- `scratch/P35U-product.diff` `4affb8918ef50c7f4ee69cd7d5128e18524d01620ee9c2a6fe2db2d880875a75`
- `scratch/P35U-tests.diff` `f31d780049f57d8516b9e9174b155c5fa2a79fa1a99b82c90ef439d26768aed0`
- `scratch/b56-probes/b56_probes.py` `42b85eaa2dd54b2c1a67be8bf8cdbe5f512b74cf90c682c912c161041b50bef6`
- `workplans/active/UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f`
- `workplans/active/UPMS_Increment_16c_Boost_P35U_Report_2026-12-26.md` `33eef6745a0d73f5a43cd5a9fe974b4b80c601c1bf60b7a3456938c10f8e9c9f`
