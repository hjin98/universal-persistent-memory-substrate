# P33R2 · True times for waiting work · 26 December 2026

SSDP 7.2.1, D4 implementation. Author: Claude (Opus 5.6). It answers Codex's review of P33R (F-B37-01 to -08) and needs an independent review itself. Base: merged state F72. In force: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13, and since 26 December Amendment 20 (D-231). The record binds draft 5 at `0d460470…9832344`, and that is the file I used. Of Amendment 20 only Text 1 is touched here. No migration, no new background work.

## What was wrong, and what is shown now

All eight findings are right. The old code guessed exact ages from partial evidence. The rule is now: an exact age only where one record proves it, otherwise "at least" or unknown (`null`).

| Finding | Was wrong | Now | Test (`test_p33r2_…`) |
| --- | --- | --- | --- |
| -01 | A pause after a failure or before a merge hid the work | The status reads outstanding work without the pauses. `paused_jobs` names the held-back jobs. Status and dispatch share one job identity | `a_pause_hides…`, `a_merge_is_shown…` |
| -02 | After a purge the age came from the note's commit | The commit counts only if no index part, live or retired, ever held the span. Otherwise the work counts from when it was first seen | `after_a_purge…`, `work_lost_later…`, `a_part_from_before_the_ranges…` |
| -03 | A rebuild request hid an older lost part. An embedding was dated as if the model had always been there | The known time stands beside the unknown cause and is marked "at least". An embedding counts at most from the start of `upmsd` | `a_known_cause…`, `embedding_waits…` |
| -04 | The first span by position gave the age | The earliest time of all counts. A time in the future is unknown | `the_oldest_time_counts…` |
| -05 | The age of new work was given as the time since the last asking | Exact after an asking in this run. After a restart, the time since the start, marked, and `null` below 60 s | `new_work_does_not_say…`, `nothing_is_claimed…`, `W53_an_idle_time…` |
| -06 | An empty first report was a full zero | Each report says since when it knows. `covered_seconds` marks a partial count. No report at all: `null` | `the_count_of_ends…` |
| -07 | A protected class could be missed | Every protected class has content in the fixture. Exceptions name table and column | `test_p33_W52_…` |
| -08 | Python read every waiting span | The database returns one row per job | timing below |

A rebuild that also takes new text is dated by that text only if no append can take it.

New or changed fields in `upms status`, all for the owner only: `oldest_due_at_least`, `paused_jobs`, `last_asked_at_least`, `observed_seconds`, `covered_seconds`. `jobs_of_unknown_age` is gone. The command prints the data as JSON, so data and text carry the same marks.

**Size:** `src/upms/*.py` 231 lines added, 142 removed, so 89 net. `purge.py`, `backup.py`, `index.py`, `lexical.py` and `lifecycle.py` are untouched.

## Where the vote decided

Before the vote each of these was a place where the old words asked for an exact answer that no record gives. Text 1 now allows the answer given here.

- The age of a merge, of a lost or outdated part, and of a part that a purge dropped: "at least" since first seen, or unknown.
- A known cause beside an unknown one: "at least".
- Paused work is shown as paused.
- The silence after a restart: "at least" since the start, or unknown.
- The number of ends with a gap in the reports: marked, or `null`.

Nothing in this piece still waits for a vote.

## What of Text 1 remains to be built

- **Witnesses.** W-53 and W-54 are not run in every listed combination. Missing: a paused append, rebuild and merge each beside a younger job in every lane, and a separate reference that knows all true times. The tests carry the true times as numbers.
- **Kept first observations.** Only the owner's status reads observe. Nothing looks between two reads, so a bound can be much smaller than the truth. Text 1 allows this.
- Texts 2, 3 and 4 are not part of this piece.

## Open points

1. What was seen lives in memory. After a restart of `upmsd` it starts again, and `observed_seconds` says since when.
2. A step of the clock can still make a recorded age wrong. Text 1 allows this. Only a time in the future becomes unknown.
3. A span that an abandoned rebuild stage once held counts as unknown, although it may never have been searchable.
4. A count of ends is unmarked only if the reports cover all 300 s. Between two polls they never do, so in practice `covered_seconds` will often stand there with a value just below 300. My first version did not mark gaps up to 5 s. That broke W-54: an end 1 s before the reports began was missing from an unmarked zero. It is corrected and has a test and a mutant.
5. At most 100 first-seen marks are kept per job. Beyond that a bound can come out too small, never too large.
6. If earlier input was deleted on the first run, the silence is only a bound.
7. That no earlier `upmsd` served is read from the start counter (`upms init` takes 1, the first `upmsd` 2) and from the absence of a restore.
8. The status still holds a database snapshot while it scans (F-B37-08). I did not measure how it competes with other requests.

## Measurements

Synthetic store with 20,002 spans, medians, load about 12 to 20. "Lines" is the time for the work lines alone.

| Case | Old, ms | New, ms |
| --- | --- | --- |
| Only new spans | 512 | 993 |
| Also an older corrected note | 1195 | 994 |
| Also held by 80 retired parts | 1203 | 1088 |
| Also 20,000 retired parts of one span | 1269 | 1317 |

Python's own processor time is 4 to 6 ms in every case. Before it was 2 ms in the first and about 163 ms in the others. The whole status took 1993 to 2829 ms before and 2467 to 2784 ms now. **The plain case costs about twice as much as before.**

## Checks

Sandbox with TCP, niceness 19, two test processes at most, load 12 to 25.

- **Old code against the new tests, each run alone:** seven failed at the fault they name (pause, known cause, rebuild with text, order, purge, asked, embedding). The merge test failed on the old field name only. The start test stopped on a missing field. For -06 a direct call showed the zero after a lost end. This was before the last changes to the silence rules. The test for parts without ranges came later and did not run on the old code.
- **New code:** every test that a mutant relies on passes when run alone.
- **A fault of my own test.** `W53_an_idle_time…` passed only if another test had run first. Its first two mutant results therefore proved nothing. The test now empties the queue itself, and both mutants were run again.
- **Mutants:** all 34 `p33r2_`, all 7 `p33r_`, the seven `p33_` on these lines and four older ones with changed anchors or a changed caller fail at an assertion on their fault. `p33r2_marks_by_one_part` survived at first, because a cloned part did not cover the note. The fixture was corrected. Seven `p33r_` mutants of removed code are gone. Anchor check: 3275 definitions, none invalid.
- **Whole modules on the final files, all passed:** `test_increment16c8c_db` (58), `test_worker_leases_db` (59), `test_index_rebuild_db` (84), `test_daemon` (35), `test_increment11e_repair_db` (19), `test_increment16c_db` (24), `test_increment16c6b_db` (22), `test_increment16c8b_db` (91), `test_increment10b_db` (57), `test_increment11a_db` (90). Skipped cases: 2, 0, 0, 4, 0, 1, 0, 16, 0, 0. T97 and T159 ran at their reduced sizes.
- **Not passed here, and the same on the unchanged F72:** four cases of `test_increment16b` (39 run; three of `HostWiring` and one of `EgressDevelopment`) and `test_S6_offsite_authenticated_log…` of `test_increment16c8a_db` (41 run). The sandbox refuses their Unix socket or system call. They must run outside it, as must the skipped cases of `test_daemon`.
- **Disk.** In the first run `test_increment16c8b_db` (18 cases) and `test_increment10b_db` (24) failed because free disk fell below the reserve of 13.74 GB. Both passed when enough was free.

## Required answers

- **Material findings:** open points 1 to 8. No agents were launched.
- **Realized results:** I produced, ran and reviewed synthetic tests, mutants and one timing. Not examined: real owner data, a deployment, a real restart of the process, a real restore, a qualification run.
- **Variants:** one design. Three versions of the SQL, chosen by query plan and time on the four cases above. The first did not finish the last case in minutes, the second needed 2169 ms in the third case. Fixtures were corrected after first runs, as told above.
- **D1/D2:** no accepted D1 or D2 text was relied on, so no tensions were searched.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `db7ace2720352f2e8bdb6879f3f58754807bc9b506c92e4103f433a838f05030` |
| `src/upms/daemon.py` | `aa39f06fccad9223cd2b4fb97cc5f4578e2a8302aa0cca203d90d9be79683734` |
| `src/upms/embedding.py` | `e5c504bc2cbaa51e443a74d01aafbeca6f7344922717c3ce4bc22d7b2ee127e7` |
| `src/upms/index_jobs.py` | `a28e46c6d5cbfbc37d3a770ae2acb61009e0aebe699e9a16c588e71220ab2242` |
| `src/upms/resources.py` | `0814d94b58a2a48fb6388815a581bdf40aa0a0e32ebcb4f095bb69c437339cf5` |
| `src/upms/worker.py` | `9154185f6b4619e6fab43c655a25ee421708774ea49ae180157faaf1800dac54` |
| `tests/review_mutants.py` | `58add1091e07f850b1962d98fc2170789d89a1b4248323d435e4fe6191a0bea1` |
| `tests/test_increment16b.py` | `483918f1b3d5960a2efed87d23a4061199b9104d10f616f98a02cdc8299f635c` |
| `tests/test_increment16c8c_db.py` | `79b33e58ae99eccbd16c2b42ff3fb0a78671a413e31073fac6e057cfd6f6da07` |
| `tests/test_worker_leases_db.py` | `b1f27311002e36c7ce3dad89a2a78e404232ee3ac420ebb3cccf26a08500d446` |
