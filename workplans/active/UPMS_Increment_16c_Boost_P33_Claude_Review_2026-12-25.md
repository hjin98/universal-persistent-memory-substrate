# P33 review · 25 December 2026

**NO-PASS, for W-53 only.** SSDP 7.2.1, D4. Reviewer: Claude (Opus 5.6). Author: Codex. The inventory (W-52), the count of ends (W-54) once a worker has reported, the sizes after a cut (A4) and the n-gram status (A5) hold. The line about work that stands still is blank or false in ordinary states. F-RP33-01 to -03 must be repaired. I tried the repair of -01 and -03 in a copy and it works.

Measured against D4 0.85 §§10.5, 10.7, 16 and 20 with Amendment 9 (A4, A5) and Amendment 10 (defaults d to f, W-52 to W-54). Amendments 12 and 13 do not change these sentences.

## Findings

**F-RP33-01 · must · One failed attempt blanks the age, for the whole lane.** `index_jobs.py`, `due_by_lane`: any row in `serving.index_retry` with a retry time makes the age of that scope and tier `null`, and one `null` makes the whole lane `null`.
- Run: a note is due, its worker is lost once, then nobody works for an hour. At 100 s the status said `oldest_due_seconds: 100`. At 3,700 s it said `null` for both lanes. After a restart of `upmsd` it showed neither an age nor `last_asked_seconds`.
- The row stays until the span is indexed. A span that can never be indexed therefore blanks the line for good.
- A key rotation does the same: the ordinary lane said `null` at 4,000 s, although `canonical.index_rotation.committed_at` holds the time. A due merge does it too (read, not run).
- For the owner: the line goes blank when work fails, which is what default e is for.
- The texts settle this. §20 asks for the age of the oldest due job. W-53 says of a worker that asks and finishes nothing: "the age grows". The test only covers a worker that asks, never a failed attempt.
- Repair: delete the `delayed` query and its branch. For a rebuild take the earlier of the open request and the open rotation. Leave a job of unknown origin out of the minimum; show `null` only if no origin is known, and say in the line that one is unknown.

**F-RP33-02 · must · An old note whose language is corrected counts as overdue since it was written.** `due_by_lane` uses `job["oldest"]`, the commit time of the span. A language correction makes the old span due again.
- Run: a note is indexed, and 100 days later its tag is corrected. The status said at once `oldest_due_seconds: 8640000` and `last_asked_seconds: 8640000`, on both lanes.
- The same follows from the code when a waiting language is found later, and when embedding is first allowed for an old scope (read, not run).
- For the owner: a false alarm of 100 days on a healthy instance.
- §20 says "since the oldest such job became due"; the job became due with the correction. The report does not name this case.
- Repair: for a span with `analysis_generation > 0`, use the commit time of the change that raised it. Until that time is at hand, treat the origin as unknown, as in -01. Add the case to the W-53 test.

**F-RP33-03 · must · After a restart of `upmsd`, "last asked" is false.** `resources.py`, `due_work`: with no poll since the start it prints the age of the job as the time since a worker asked.
- Run: both lanes asked, `upmsd` restarted 1 s later. The status said `last_asked_seconds: 171`. `waiting_without_worker_seconds`, in the same answer, said 0.
- The texts say "since the first due time, if none **ever** asked". The program knows only that nobody asked since its own start.
- Repair: with no poll, count from the later of the due time and `Processing.started`. If the due time is unknown, count from `started`.

**F-RP33-04 · should · Zero ends is printed when the number is not known.** `resources.py`, `status`: before a lane's first poll after a start of `upmsd`, `worker_ends` says `{"count": 0, "last": null}`. The ends are known only when the replacement asks, after a pause of up to 30 s. The report names the gap, but the line does not show it. Repair: `"count": null` while `last_poll[lane]` is `None`. An end between two polls stays invisible until the next one; README says "reported", which is enough.

**F-RP33-05 · limit · The W-52 witness is only partly independent.** The test repeats the product's list of eight tables, so a table missing from both is not noticed. I compared the list with the migrations: every sealed `canonical` column is counted. Not counted are derived copies, which is right, and `upms_meta.lifecycle_stage`, which holds the text of a replacement until it commits. Read the tables from the catalogue in the test (`canonical` columns named `sealed`). Also: without the condition on the logical tombstone the test still passes.

**F-RP33-06 · limit · No test reads the status as somebody other than the owner.** The new lines are owner-only in the code. One assertion would hold that.

## Is each line true, private and free of waiting?

| Line | True | Source unavailable | Reveals |
| --- | --- | --- | --- |
| `live_inventory` | Yes. A pending purge counts in the bytes, not in the revisions | Same numbers with object reads and key unwrapping made to fail. They come from the catalogue and say nothing about lost files | Two totals, owner only |
| `due_work` | No: -01 to -03 | As above; the lines are still given | Lane and seconds, owner only. No scope name |
| `worker_ends` | After the first poll, yes; before it, -04 | Kept in memory | Count and one of four fixed reasons, now owner only |
| Sizes after a cut | Yes: exact, exact 0, lower bound, `null` | A stopped count is named | Only scopes that the held right covers |
| `degraded: n-gram only` | Yes | – | Languages of the readable population only |

**Waiting.** The new lines read one database snapshot and hold the scheduler's lock only for a small calculation. With the commit lock held and all event and span rows locked by another session, the status took 0.03 s. With object reads and key unwrapping failing, it still answered. An older part of `status` (`payload_repairs`) does read object files, once per damaged payload. If the database does not answer, there is no status at all; no line is guessed.

If a daemon starts closed after a restore, `status` returns before these lines, so it claims nothing.

## The open question: when is a job due (W-53, D4 §20)

The author's SERIOUS CHALLENGE is right about a gap, but the gap is smaller than the report says.

| Case | Settled by the texts? |
| --- | --- |
| New text; a rebuild that was asked for | Yes: its commit, its request. Both survive a restart |
| Key rotation | Yes: `rotate` records the commit that made it due |
| Language corrected or found later | Yes in meaning: the commit of the change. The program uses the wrong time (-02) |
| Retry after a failure or a lost worker | Yes: W-53, "the age grows". A retry does not start anew |
| Merge, damaged part, outdated version, embedding newly allowed | **No** |
| Last asking, after a restart of `upmsd` | **No**: "none ever asked" cannot be known |

Proposed text for D4 §20, after "(`null` at zero)", for the owner's ratification:

> A job is due from the commit that made it necessary: that of the new text, of the language change, of the rebuild request or of the key rotation. A failed or lost attempt does not change this time. Where no such commit exists (a merge, a damaged or outdated index part, an embedding newly allowed), the job is due from when `upmsd` first found it. `upmsd` does not keep that time, or the time of the last asking, over a restart: it then counts from its start and says "at least". A job whose time is unknown never hides the known age of another. Before a kind of work has asked for the first time after a start, its number of ends is `null`, "not known".

New W-53 states: one failed attempt, then an hour; a corrected language on an old note; a restart 1 s after an asking; a merge due beside an older note. The code can be repaired now for every "Yes" row.

## Answers

1. **Repaired at the cause?** c6 (A5), c7 (A4) and c8 (W-52): yes. W-54: yes, except -04. W-53: no. The report says that retries give `null`, but not that one such job blanks a whole lane, nor -02 or -03.
2. **Broken or weakened?** Nothing found. `test_R3_01_…` now asks for `lower_bound` where it asked for `unknown`; Amendment 9 A4 demands that. Coordination records are now counted scope by scope, which A4 needs.
3. **Do the tests fail for the right reason?** The two planted faults I ran again failed at their intended assertions. The W-53 test also passes with the repair of -01 and -03, so nothing depended on the `null`. The tests use a held clock and do not depend on the date. My first run of `test_worker_leases_db` had 24 errors, "fenced", as the author reports; with `PGCTLTIMEOUT=150` all 58 passed. That limit on this machine belongs in the test setup.
4. **Smallest clear change?** Yes, apart from the `delayed` branch, which can go.

## Checked, and not checked

Run: the new tests for W-52, W-53 and T159 (3 passed); `test_worker_leases_db` (58 passed, after the first run above); six probes of my own; three of these probes and the W-53 test again with the repair; three mutants (two of the author's failed as intended, one of mine survived: -05).

In the probe of -01 I called the program's own `abandoned` with a stand-in job and without its barrier check; no real worker was killed. The restart in -03 was a new `Processing` object, not a new process.

Not checked: the full T97 year, the 100,000-event timing, the author's wider suite, T60 as a run, a real second user, a real restore.

The merged copy differs from the hashes in the author's report in seven of twelve files, because other pieces are merged in. I read the P33 parts in the merged copy.

| File | SHA-256 |
| --- | --- |
| `scratch/P33.diff` | `30fab986066bea7fabaedcd693663d0adae98bfe2a2ae8c02ed51025f4e6cd5d` |
| P33 report | `06df08ac29940d47a7729d4143b8d56fd857dece4bd69b87e4596640f30ed264` |
| `src/upms/README.md` | `0b432e18ec4db595884406f2867be13b6c1eabddda713bd7f5b00018ea3a68c3` |
| `src/upms/daemon.py` | `52f5b15929712818b213dd6573d7a0da3320d03d0d9c79e5c5bca35bfcf73bd1` |
| `src/upms/discover.py` | `02d44f822319b73884bb718b30ddb39dc85bec784f1af54dcbcf286447003dc4` |
| `src/upms/index_jobs.py` | `d01bcdb6e0e1eafe07a560322d4de3134f9515286949d68e9f5e36a7cf138258` |
| `src/upms/resources.py` | `393ffac3f4e9b2511a0b6540cb32316ca51d2f7689170f3f379a5732b7f0fd7a` |
| `src/upms/search.py` | `76af79e3bfa478356d8abbeda83ce90e122dea8ef8e484efe3bc4805ac016c17` |
| `src/upms/worker.py` | `ab2fdd4909eebb10487c203e9195e1defebcb20367837e5ab13d499601e84b03` |
| `tests/review_mutants.py` | `50a017d07b38b18f2c68d282d3a19cfb77787de3dbce6788c62cc4fc6ec4d5b3` |
| `tests/test_increment11b_db.py` | `c49851aad6989afc92da6bfeec08847dd8593c5cef35958f6a92f6208c2f1080` |
| `tests/test_increment16c6a_db.py` | `a785d9b247e24691a2c5491f21271043e8148e0f4c12f140d84a790c721f339a` |
| `tests/test_increment16c8c_db.py` | `f3631971d3dc13486d9f259cdc05dda492cb77e7e94cfaebf36a6e255e950df1` |
| `tests/test_worker_leases_db.py` | `a8654e497908809008ba1cba83a82b9a419a562825558045ffd943c043c3946b` |
