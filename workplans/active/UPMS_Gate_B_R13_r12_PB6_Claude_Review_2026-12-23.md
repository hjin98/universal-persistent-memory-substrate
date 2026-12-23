# UPMS Gate B R13 r12 · PB6 · Claude review

23 December 2026 · SSDP 7.2.1, no `protocol_version` assigned · Subject: part B round 6, the change against the round-5 code

Reviewer: Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code. Claude wrote most of the r12 text and the disposition, so this is an outside review of the code only.

## Verdict: PASS

**The change passes. Row T14 is met in the fixture on this code.** The verdict rests on the integrator's own run for the tests that need Unix sockets.

- The blocking point is closed. An anchor quota hit with WAL above 384 MiB or 512 inodes now gives one row on line 107. I ran this with real files and the real sampler, at the limit and just past it.
- I found no lost, doubled or wrongly placed row in the ordinary paths. One case still leaves no row: a user who interrupts the wait for the stop (F-PB6-01). It does not block.
- T14 did not fail on how server messages are read. So that choice does not go to the owner now.
- **No SERIOUS CHALLENGE.** The ratified rules used here are clear and can be built.

## The old findings

| Finding | State | What I saw |
|---|---|---|
| F-PB5-01, quota hit not attributed to WAL | **Closed** | Real files: 368 MiB gives lines 106 to 108; 384 MiB plus the folder itself gives 107. 511 files plus the folder give 106 to 108; 512 plus the folder give 107. One row each time. The WAL overrun is a note. |
| The removed test | **Back in substance** | The new test runs through the helper to the ledger, for the live and the stopped sample. It no longer checks one block or one inode over. A separate limit test does, and it caught my edit. |
| F-PB5-02, a later mismatch took the first place | **Closed** | Quota hit, then a changed mode: the quota row stays and the mismatch is a note. Run for the anchor and the verifier. |
| F-PB5-03, slow or missing server | **Closed** | A clean stop after 12 seconds: no row. Never started: no row. Stop already proved, same call again: no row. |
| F-PB5-04, full shared memory | **Closed** | Real PostgreSQL 16.15: code `53100`, no signal from the log or the SQL error, no row. |
| F-PB5-05, temporary file limit | **Closed** | Real server, plain and inside a database function: line 108. The source is left out. |
| F-PB5-06, decrypted data stays | **True as a limit** | The new sentence is right. The owner must be told. |
| F-PB5-07, twelve guards without a test | **Closed** | By reading, each guard has a fitting edit. The author's logs show 29 edits caught and the controls passing. I did not repeat them. |
| F-PB5-08, small limits | **True as limits** | `WARNING` is read and the prefix is pinned. The rest is named, also that PostgreSQL gives no cause when writing its relation cache file fails. A real quota hit there can be missed. |

## New findings

### F-PB6-01 · Low · does not block · An interrupt during the wait leaves no row
- **Run:** quota hit, then an interrupt (Ctrl-C) while the holder waits for the server to stop. The interrupt leaves the stop at once. No row is written. The holder also does not know that a fault happened: in the same process, the next write phase was admitted.
- **Cause:** `stop_cluster` catches ordinary errors only. The fault is recorded after the stop, because the WAL line needs the stop observation.
- **Why now:** the gap is old, but the wait was 10 seconds and is now up to 420. A user who sees nothing for minutes may well press the keys.
- **Likelihood:** low. It needs a fault, a slow stop and an interrupt. In real use the process normally ends, the helper stops the servers, and the residue and the fence stay for the owner. A Ctrl-C in a terminal also reaches the helper, which then is lost and cannot record at all.
- **Smallest repair:** let `stop_cluster` treat an interrupt as a failed stop. I tried this one-word change in a copy: the quota row was written and the next phase refused. The first error is then raised in place of the interrupt. Or name it as a limit.

### F-PB6-02 · Info · does not block · A crash on a full WAL gives lines 106 to 108, never 107
- **Run:** WAL at 400 MiB, the WAL write fails, the server panics and exits. The live sample cannot read the dead server's open files, so it holds. The stop is not proved, so no stopped sample is taken. Row: lines 106 to 108.
- **Judgment:** this follows the rule. r12 §5 says that a sample holds if those files cannot be read, and that an overrun without attribution goes to the three lines together. The record is wider, never milder. Earlier rounds did the same.
- **Likelihood:** fair among real WAL overruns, since a failed WAL write makes PostgreSQL panic. The owner should know that "106 to 108" can mean "WAL was full".
- **Repair:** none needed. Name it.

### F-PB6-03 · Low · does not block · Five new guards have no test that fails
r12 §17 asks for one for each guard. All five work today. I ran the first one for the verifier; the others are by reading or by probe.

| Edit that no T14 test noticed here | What it would do |
|---|---|
| The delayed reply is dropped for the verifier, on the helper side or on the holder side (two edits) | The mismatch would again take the first place. On the holder side the channel closes and the row is lost. Only the anchor is tested. |
| The WAL line is used although the quota hit was on the sockets folder | The helper would refuse the request, and the row is lost. |
| The WAL line replaces line 108 after a temporary-limit hit | Wrong line. |
| A later quota text replaces an earlier temporary-limit hit | Wrong line. |
| The pin of `lc_messages` is removed | Only the other three log settings are asserted. |

One more edit is not a guard but worth knowing: a bound of 60 seconds in place of 420 passes all tests.

**Smallest repair:** one verifier case in the delayed-reply test, three short cases and one more assertion. This can go with the next change to these files. It needs no round of its own.

### F-PB6-04 · Info · does not block · For whoever builds the next callers
By reading. No product caller reaches these today.
- An ordinary stop of the anchor or verifier that calls `read_stopped(after=True)` directly must record a refusal itself. The helper no longer does.
- A stop that was already proved skips the check that the server log was read to its end.
- For the source, a temporary-limit hit hides a later real quota text, because the first signal is kept and then left out.
- The shared-memory type is not pinned. Only the type `mmap` would put these files inside the scope. `initdb` does not choose it.

## Answers to the questions

1. **Old findings.** See the table. All closed, or true limits.
2. **The 420 seconds.** The sum is right: 2,816 MiB at 8 MiB/s is 352 seconds, plus 60, rounded up. 2,816 MiB is the ratified quota of the larger cluster, so no stop can have more of its own data to sync. The 8 MiB/s is the same assumption as in the other bounds, not a measurement. T15 must test it on a busy disk. No ratified rule sets a time, and none is broken.
   - *A waiting holder* keeps its shared locks for up to seven minutes. An owner command is refused as busy during that time. That is right, since the server still runs.
   - *A lost helper* or an answer that takes over 5 seconds ends the wait at once. Then no row is possible, and the error says so. This is as before.
   - *After the bound* nothing is killed. The row says failed stop and the attempt is held.
   - *A user who interrupts:* F-PB6-01.
   - *Never started, or stop proved:* handled rightly.
3. **The delayed reply.** I ran ten cases for the anchor and three for the verifier: mismatch, unproved preflight, quota, another refusal and a system error, with and without a first fault. Each gave exactly one row, with the right scope and class, and nothing was written at the moment of refusal. Callers: the restore and the verifier stage record in order. When a server is stopped right after a birth mismatch, the birth mismatch gets the row. The refusal after that stop is then only the general note that the stop is unproved. That loses a detail, not a row.
4. **The signals.** The limit hit needs both the code and the exact text, so ordinary text does not pass. The four log settings are on the command line of every server that the reader reads. They beat the configuration files, and each session checks them again. On a real server every log line had the expected form. Before the settings load, a line may lack it; such a line cannot be about a full scope. Missed hits: the relation cache case and a torn last line, both named. Text raised by a database function can still pass in the log, now also at `WARNING`; also named.
5. **T14: PASS.** Quota hits are imitated here. T15 still owns the real ones.
6. **Anything else.** Nothing needless in the change. It touches no other product file than the two listed.

## What the owner must know before binding part B

The list of the PB5 review stays, without F-PB5-02 to -05. Add:
- the reading of the disposition for F-PB5-05 (a temporary-limit hit is a qualification failure on line 108 or 111);
- a stop can take up to seven minutes, and an interrupt in that time can leave no row, if F-PB6-01 is not repaired;
- a crash on a full WAL is recorded on lines 106 to 108.

## What I ran

At low priority, at most four test processes at a time.

| Run | Result |
|---|---|
| All T14 tests of the two modules | 25 run: 23 OK, 1 skipped, 1 blocked |
| Own probes through the real helper to the enrolled ledger | 30 cases: 5 with the real sampler, 2 on order, 4 on a missing or proved stop, 2 on a slow or interrupted stop, 2 on birth, 1 with limit and WAL together, 10 on the delayed reply for the anchor, 3 for the verifier, 1 trial repair. All as described above. |
| Own probes with a real PostgreSQL 16.15 over TCP | Shared memory full, temporary limit twice, a restore with a cut page, a failing status file |
| Own edits | 13 single edits and one control. 5 caught, 8 not. Of the 8, six are in F-PB6-03, one is the 60-second bound, and one (no record after a birth mismatch) should be caught by the native test, by reading |

**Not run, because the sandbox forbids Unix sockets or lacks the relocatable server:**
- `test_T14_anchor_restore_records_after_real_stop_and_post_stop_sample` (skipped);
- `test_T14_pinned_backend_reports_temp_limit_and_excludes_function_sql_text` (blocked; I ran its limit part over TCP).

For these I rely on the integrator's run and the author's logs. The logs agree with the counts in the report that I compared.

## Not examined

- Real quota, ext4, mounts, LUKS, crash durability, a real busy disk or a stop of several minutes.
- The author's 29 edit runs and the wide regression runs, beyond their logs and summaries.
- The rest of A and B, and the other work on the merged branch. Archived workplans.
- The owner tool's pins. I read the author's pin log only.

## Required answers

- **Material findings:** F-PB6-01 to F-PB6-04; none blocks. I launched no agents.
- **Realized results or gate evidence:** yes. I ran and reviewed fixture results, and this review is gate evidence. I examined the whole change, the clauses named in the task, the logs and the runs above. "Not examined" lists the rest. I judged a result material if it could leave a required record, guard or row wrong, missing or without evidence.
- **More than one variant:** one candidate was reviewed and nothing was selected for it. I made 13 single edits, all chosen by reading before any result, and one control. I made one trial repair for F-PB6-01 after I saw the result. My probe file first failed to write its output, and the verifier probe needed two corrections of its set-up. One restore probe first ran on the wrong database and hit nothing; I used the corrected one. The first start of the edit runs was cut off by the sandbox and repeated. No held-out data applies.
- **Recorded tensions:** I relied on no D1 or D2 text. For r12, r2 §11 and capacity r6 I searched the active workplans in this copy for challenge numbers. Those that touch these texts are as in the PB5 review: SC-B1-1, SC-R13A-1, SC-R13A1-1, SC-CAP-02, SC-R4-1, SC-R5-INIT and SC-RB1R34-1. The reviews and the ratification record that raised or carried them assert them. I did not check the state of each again. None changes a finding here. I could not reach archived workplans, the Git host's issues or owner conversations.

## Files reviewed

The four changed files have the hashes that the report states.

| File | SHA-256 |
|---|---|
| `src/upms/gateb_b3_helper.py` | `2f6a08f11a7d56e99770c10eddbf986aeae8e0077b333608042812cfcf6dd175` |
| `src/upms/gateb_b3_workload.py` | `88eeeccc28a62c7d15862383855fe3fe6be2a69dd23dbc7344da8f89131b846d` |
| `tests/test_gateb_b3_capacity.py` | `fe0e95615f8cec7a7476a290eb3405b72a2e38d761b042ad0eccbf94d8888c7a` |
| `tests/test_gateb_b3_glue.py` | `aa644b46c9faf9e15c843f37ca1dcd16e61b7d8b6f6b29801dfff0d131c79823` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_PB6_2026-12-23.md` | `29c694dec6a75523bc81453f1469cf0eec170b932232290ffb6196b075724816` |
