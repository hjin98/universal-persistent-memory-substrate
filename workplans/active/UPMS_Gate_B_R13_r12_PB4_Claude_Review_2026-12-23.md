# UPMS Gate B R13 r12 · PB4 · Claude review

23 December 2026 · SSDP 7.2.1, no `protocol_version` assigned · Subject: commit `c127f89` against `6541adb`

Reviewer: Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code. Claude wrote most of the r12 text. So this is an outside review of the code only. It is no independent opinion of r12.

## Verdict: NO-PASS for a fixture binding of part B

This round is a large step. The path from a fault to its ledger row now exists and has real tests. Four of the seven findings are closed, and F-PB3-06 stays a recorded limit. All holds are in force. I found no path that admits, credits or releases something r12 refuses.

**Row T14 is still not met.** Three small gaps block it:

1. A real quota hit can be recorded as a write fault (F-PB4-01). This is new. Before this round such a hit was only missing.
2. One family of PostgreSQL messages is still lost, although the report lists it as covered (F-PB4-02).
3. The public entry of the test restore finds a mismatch and records nothing (F-PB4-03).

In each case the operation refuses. In the third the attempt is not held: once the folder is put right, the next write phase is let through.

**No SERIOUS CHALLENGE.** The ratified text is clear on these points. One question of reading goes to the integrator (F-PB4-04). The repairs are small and stay inside D4.

## Prior findings

| Finding | State | What I saw |
|---|---|---|
| F-PB3-01, a quota hit loses its class | **Partly** | Case A is closed. Another error number no longer hides the message; my edit that brings this back is caught. The named message forms of case B are recognized. Open: F-PB4-01 and F-PB4-02. |
| F-PB3-02, a mismatch loses its record | **Partly** | The WAL sample, `connect`, the temp check, `archive.validate` and received folders now keep the type and record it. Open: F-PB4-03. |
| F-PB3-03, the path has no test | **Closed** | Four classes run through the real channel to the ledger of an enrolled fixture host. I ran these tests. The author's logs show all 23 edits caught, each with a fitting assertion. For the native restore I rely on the logs. F-PB4-05 names smaller guards that remain. |
| F-PB3-04, wrong scope | **Closed** as reported | A misfit of the whole disk gives a row without a scope. A different case is F-PB4-06. |
| F-PB3-05, a second row | **Closed** | The next restore reuses the refusal, and the ledger stays the same. F-PB4-07 names a side effect. |
| F-PB3-06, the protocol model | **Recorded limit** | Unchanged. The report names the three points. |
| F-PB3-07, small test gaps | **Closed** | All six edits are caught in the author's logs. I ran the recovery tests here. |

## Blocking findings

### F-PB4-01 · Medium · A quota hit can be recorded as a write fault

- **Rule:** r2 §11 keeps the two cases apart. A writer at its hard limit is a qualification failure. A write fault needs "capacity proved". Capacity r6 line 238 says "capacity proved available", and "Capture enough evidence for the distinction". T14: "each with its own record".
- **Where:** `gateb_b3_helper.py`, `_proved_space_fault`, `_writer_code`, `_diagnostic_errno` and `Child._postmaster_output`.

**Case A: the room comes back before anyone looks.** A short write names no cause, so the code asks whether the scope is full. It asks after the stop. By then PostgreSQL may have cleaned up.
- **Run:** a real PostgreSQL 16.15 with the verifier's settings runs the stage's own `CREATE DATABASE`. A small shim cut one page in half, as a quota with 4 KiB left would do. The server said `could not extend file "base/16384/12643_vm": wrote only 4096 of 8192 bytes at block 0`. It then removed the new database folder.
- **Result:** 10,061 blocks of 4 KiB at the highest point, 9,674 after the stop. A scope that was full now has 387 free blocks. I gave this message and this view to the whole stage path, with a stand-in for the connection. It stops the verifier and records `write_fault`. With the view at the time of the fault it records the quota hit.
- **How likely:** pages have 8 KiB and quota blocks 4 KiB. So a hit in this statement can well end in the middle of a page.
- **Limit:** for a plain table load into the anchor I saw no space come back after the stop. The stage is the clear case.

**Case B: the vague message beats the clear one.** The first message that is recognized wins. After a short write the next failing write often says "Disk quota exceeded".
- **Run:** server output with the short write first and then `PANIC: could not write to file "pg_wal/xlogtemp.7": Disk quota exceeded`, with room in the scope afterwards. Result: `write_fault`. The second line alone gives the quota class.

**Why the tests miss it:** the scope view in the stage test is a constant. It never changes between the fault and the stop. My edit that asks before the stop is not noticed either.

**Smallest repair:** let the quota text win wherever it stands in the chain or the output. For a short write without it, do not take a later view as proof of capacity. Record the qualification failure of the cluster's lines together, as r12 §5 says for an overrun that cannot be attributed. Or take the view before anything is cleaned up, if that can be shown. Test with a view that changes.

### F-PB4-02 · Medium · Quota hits in PostgreSQL's status files are still lost

- **Rule:** as F-PB3-01. The disposition asks for the message forms of the pinned program, "all of them".
- **Where:** `_POSTGRES_WRITE` and `_POSTGRES_SHORT_WRITE`, the forms that start with a capital "Could not".
- **Cause:** PostgreSQL writes these forms on the `DETAIL` line. The code reads only the main message and the `ERROR`, `PANIC` and `FATAL` lines. So these forms can never match.
- **Run:** I made the checkpoint of a real server fail on `pg_xact`. The server wrote:

```
ERROR:  could not access status of transaction 0
DETAIL:  Could not write to file "pg_xact/0000" at offset 0: No space left on device.
```

- **Result:** not recognized, and not with the quota text in that place either. Through the whole restore handler: the anchor stops, but there is **no class and no ledger request**. A WAL file message in the same place is recorded.
- **Why the test misses it:** it hands the parser the detail text as if it were the main message. The catalog log marks these forms as covered in the same way.
- **Also seen here:** the real cause was a short write. For these files PostgreSQL itself then prints "No space left on device". So that text is no proof that no quota was hit. With a full scope the code calls it `preflight_unproved`.
- **How likely:** rare. These files grow slowly. I count it as blocking because F-PB3-01 was blocking for the same loss, and because the report states the opposite.
- **Smallest repair:** read the detail field, and the `DETAIL` line that follows `could not access status of transaction`. Take the test text from a real server.

### F-PB4-03 · Medium · The test restore finds a mismatch and records nothing

- **Rule:** r2 §11, verified mismatch: "Hold before the next writer … Record the observation for the owner."

**Case A: the public entry.** `archive.test_restore` (1217) asks for the connection address before it enters any phase. That checks the socket folders.
- **Run:** I changed the mode of `scope-sockets`, and in a second run of the anchor's own socket folder.
- **Result:** `ScratchMismatch` leaves the function. No ledger request, no stop of the anchor, and the fault is not remembered. After the folder was put right, the next write phase was let through.

**Case B: the samples during the stop.** If another error comes first, a mismatch that the stop samples find becomes a note only (`archive.py`, handler of `_restore_anchor`).
- **Run:** the restore times out and the mode of the anchor scope has changed. Result: two notes `b3_anchor_wal_inventory_unproved`, **no ledger request**. If the sample comes first, the record is written.

**Smallest repair:** in A, make the address check inside the recording path. In B, keep a mismatch that the stop samples find and record it if the first error has no class.

## Findings that do not block

### F-PB4-04 · Medium, for the integrator · A WAL overrun leaves no row
- **Text:** capacity r6 line 238: "When an admitted real writer exceeds its envelope, record a qualification failure and hold." It also speaks of "recording on the ledger". r12 §5 calls the sample above 288 MiB "an admitted-phase qualification failure", and a stop above the full line a failed stop.
- **Run:** a charge one byte above each limit, through the whole handler. The anchor stops and the error stands. There is no ledger request.
- **Why it does not block T14:** r12 §15 names a writer "at its hard limit". The WAL line has no hard limit of its own. Earlier rounds had the same behaviour and no review raised it, the PB3 review included.
- **Needed before binding:** decide whether line 238 asks for this row. If yes, two more names join the qualification failures. If no, name it to the owner.

### F-PB4-05 · Low · Some new guards have no test
r12 §17 asks for a test for each guard. These edits went unnoticed. By reading, the guards work today.

| Area | Edit |
|---|---|
| Order | A mismatch at `connect` inside a cluster phase waits for the stop. Two edits record it too early. A third leaves the phase mark set. |
| Order | The verifier's class is decided before the stop. This belongs to F-PB4-01. |
| Scope | The helper ignores the scope that the error names; so does the selection phase; so does a write fault that turns out to be a misfit of the disk |
| Stop | A verifier that died without a known message is not stopped and proved |
| Latch | The helper's own first-fault guard is removed. The other side still covers it. |
| Binding | The instance is not compared; the enrollment need not be active; a row without a scope is allowed for every class |

### F-PB4-06 · Low · A fault of the socket folder is charged to the data lines
PostgreSQL keeps a lock file next to its socket. The new forms `create lock file` and `write lock file` match it. A quota hit there is recorded for `scope-anchor`, lines 106 to 108. The file is in `scope-sockets`, line 114. I ran both forms. Two free inodes are checked just before birth, so this needs an injected fault. **Repair:** leave out a lock file that lies in the socket folder, or give it its own scope.

### F-PB4-07 · Low · The first fault silences a worse one
A preflight hold is recorded. Then the anchor hits its quota while it stops. There is no row and no note. The attempt is held either way. One row for each attempt is a fair reading of F-PB3-05. **Repair:** add a note to the error.

### F-PB4-08 · Low · Restored text can pass as a quota message
The code searches the output of the restore program line by line. That output can quote a row of the data. I stored a text with a line break and `ERROR:  could not write file "a": Disk quota exceeded`. The restore then failed on a check constraint. The parser found a quota hit. The server's own log is safe, because it indents such lines. The parser did this before this round. **Repair:** read only the line that starts with `pg_restore: error:`.

### F-PB4-09 · Info · A fault that PostgreSQL only logs
A quota message at level `LOG` is not read. The statistics file at shutdown is such a case. The pattern lists its forms, but they cannot match.

## The questions of this round

| Question | Answer |
|---|---|
| Which cause wins | A mismatch or a named class first, then the first quota or disk-full number, then the messages. Only the messages are in the wrong order (F-PB4-01). |
| Wrong class or scope | Yes, in F-PB4-01, -06 and -08. |
| Stop, drain, sample, record | Right for the anchor, the verifier and a refused socket folder. A birth that the helper refuses is recorded before the anchor stops. That is a preflight or a mismatch, for which the text asks no earlier stop. |
| First-fault latch | It blocks no lawful step: stop, poll, the stopped check and drain still work. A new attempt starts clean. It can silence a later fault (F-PB4-07). |
| Append that fails | Right. The error carries a note, the ledger is unchanged, and launch, health and write phases refuse. |
| Policy and owner stores | Not written. The test compares both, and I ran it. |
| Quota hits in the selection folder | Right. The decryption library passes the error number on. |
| Other rows of the table | I found nothing taken away. A wrong working folder for `validate` is now refused inside the phase, still before any write. |

**Holds.** I checked the ones this change could touch: the initializers, `verify-restore`, READER, the unplaced writers and the installed routes. All are in force.

## The author's failed runs

| Run | My view |
|---|---|
| Standby startup | No defect here. The log shows PostgreSQL syncing its folder for over 50 seconds on a busy disk. |
| `revision_conflict` and `purge_priority` | No defect here. A pending deletion refuses a new index job. The code is in `index_jobs.py`, which did not change, and the test uses the old validation route. The same test passed and failed on the same files. The reason for the first refusal, at publish, was not kept. So this is likely, not proved. |
| Owner sweep under an alias path | No defect here. The failures lie in five modules: host, storage, upgrade, routing and the L0 kit. The first four pass in the author's runs under a normal path. |
| Nine L0 kit failures | The Git folder above the export, as known. |

The full run should watch the index test. If it fails again, keep the reason.

## Acceptance table and limits, parts A and B

| Row | My view |
|---|---|
| A1 to A10, T3a to T13 | As in the PB3 review: met in the fixture. This change does not touch them, except as answered above. |
| T14 | **Not met.** F-PB4-01, -02 and -03. |
| T15 | Not run. Held by r12 §17. |

**The list of limits is right as far as it goes.** Before binding, the owner must be told:
- T15 is open: real quotas, isolation between scopes, crash durability. Until then a quota hit is only imitated.
- F-PB2-08, and the three points of F-PB3-06.
- All held parts that the report names: installed setup, open, teardown, restore and initializers, `verify-restore`, READER, lines 112 and 113, scratch control and registration, spool and diag, line 115, views that cannot discriminate, and readiness resumption without a marker.
- **To add:** a fault during an initializer or while a cluster starts has no product caller that records it. Today only tests start the anchor and the verifier. The installed caller must do this.
- **To add:** one row for each attempt. A later fault gets none.
- **To add, if not repaired:** F-PB4-04 and F-PB4-06 to -09.

## The smallest work before asking again

1. F-PB4-01 and F-PB4-02, both in the message reading and `_proved_space_fault`.
2. F-PB4-03, two places in `archive.py`.
3. A decision on F-PB4-04.
4. Tests for these, with message text from a real server and a scope view that changes. Add the order and scope guards of F-PB4-05.

## What I ran

All runs used the reviewed files at low priority, next to other work on the host.

| Module | Result here |
|---|---|
| `test_gateb_b3_glue` | 134 run. 7 native tests skipped, 2 tests blocked (6 errors), the rest OK |
| `test_gateb_b3_capacity` | 7 run. 4 blocked (6 errors), the rest OK |
| `test_gateb_recovery` | 30, OK, with a real PostgreSQL |
| `test_gateb_integration` | 52, OK |
| `test_gateb_b0d` | 48, OK |
| `test_gateb_nonce` | 24, OK |
| `test_gateb_upgrade` | 55, OK |
| `test_gateb_routing` | 69, OK |
| `test_gateb_scope_a2` | 36 run, in six parts. 2 A10 tests blocked (10 errors), the rest OK |

**Blocked** means that the sandbox forbids Unix sockets. For the blocked and native cases I read the author's logs, which show them OK.

**Own probes:** a real server with a failing status file; the stage statement with one page cut in half, at three places; two table loads with the space measured before and after the stop; a restore of a row with a line break; the decryption library with a failing output; and eight cases through the real restore, stage and `test_restore` functions with a stand-in for the helper channel.

**My mutants:** 37 single edits, each in its own copy with the tool's pin updated, and one control without effect, which passed.
- **17 caught:** among them the masked error number, the mismatch type in the reply, the two short-write rules, the scope of a disk misfit, the order in `archive.validate`, the state of the ledger head, and the temp check.
- **20 not caught.** Twelve are in F-PB4-05. One removes the rename form from the message pattern. One is the record after a refused socket folder; by reading, the author's native test catches it. For six I found no route on which they matter: the two walks through the chain, the default scope for the custody phase, the order inside `prepare_selection`, the empty reason in the selection phase, and the early return for a known class.

I ran each edit against the tests of its area. The survivors also ran against the other fixture classes of the glue module. Native tests could not run.

## Not examined

- Real quota, ext4, mounts, LUKS, crash durability or reboot. My shim imitates the cut page and not the quota.
- Native clusters over Unix sockets. I used PostgreSQL over TCP.
- The modules owner, protocol, adapter, enablement, host, storage, archive, backup, the increments and the L0 kit. I read their logs only.
- The author's 31 edits. I read their logs and did not repeat them.
- The parts of A and B that this round did not change. Archived workplans and other agents' notes.

## Required answers

- **Material findings:** F-PB4-01 to F-PB4-09. I launched no agents.
- **Realized results or gate evidence:** yes. I ran and reviewed fixture results, and this review is gate evidence. I examined the whole change, the clauses named above, the logs and the runs above. "Not examined" lists the rest. I judged a result material if it could admit something r12 refuses, refuse something it admits, or leave a required record, guard or row wrong or without evidence.
- **More than one variant:** one candidate was reviewed and nothing was selected. The 37 edits were chosen by reading: 32 first, then five more for areas I had left out. Survivors ran again against more tests; one of them was then caught. The stage probe ran first with a file size limit, which hit the WAL and did not reach the case. I then wrote the shim. It ran with three cut points. One gave the clear result that I report. The other two gave the same message family, but no more free space at the end than at the highest point. No held-out data applies.
- **Recorded tensions:** I relied on no D1 or D2 text. For r12, r2 §11 and capacity r6 I searched the active Gate B, owner and pilot-profile records in this copy for "SERIOUS CHALLENGE" and challenge numbers. The ones that touch these texts are the same as in the PB3 review: SC-B1-1 (r12 answers it; it closes for implementation when a reviewed implementation is bound), SC-R13A-1 (answered by r7), SC-R13A1-1 (answered by Erratum 1), SC-CAP-02 (carried by capacity r6; READER is held), SC-R4-1 and SC-R5-INIT (carried; the initializers are held), and SC-RB1R34-1 (instance layout; a later owner record says that layout r5 answers its D3 part). None changes a finding here. I report these entries and do not close them. I could not reach archived workplans, the Git host's issues or owner conversations.

## Files reviewed

The nine changed files have the hashes that the report states. All 14 pins in the owner tool match the files here.

| File | SHA-256 |
|---|---|
| `ops-draft/upms-luks.sh` | `ef27d0530f32de6c698a486e083c57fa5f379d6e768594e90904f5692973afe7` |
| `src/upms/archive.py` | `dff075942e4a43c05be26014373758465db58241c1690c2d49a0970850e27979` |
| `src/upms/gateb_b0d_launch.py` | `1fd48a1d35d573f2d419dbcceee5614263b7750b9d6a05bea6f98bda24349a84` |
| `src/upms/gateb_b3_capacity.py` | `c7e5eb299fefe4641eae6489e57da93958461f418d5d92fe03348c683d781649` |
| `src/upms/gateb_b3_glue.py` | `6af9218d745bf43613b9e8736dc41a7493251c5003b84a2ac372f3539c534932` |
| `src/upms/gateb_b3_helper.py` | `4e22027e268b06a1afd0a0b099be1bf668e411a3015d732af055e60a892e4031` |
| `src/upms/gateb_b3_workload.py` | `995157a097b537441d5fefb40e9c1cdc2fc6e082214c4811e4518dbb5f7552d4` |
| `tests/test_gateb_b3_capacity.py` | `34b8fdd1548cbf7e016c89796174a7173f7628d0dd37a115165a6fbb4df1c2e0` |
| `tests/test_gateb_b3_glue.py` | `d2dde0bb14785f9ad3c98a53c9538dff156061fc9820186513711ee3e26dcff0` |
| `tests/test_gateb_recovery.py` | `bb3cb0fde71f71469be3191d5a10ef17a81b60ff0e2a1c359e82c4d497c4cfed` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_PB4_2026-12-23.md` | `fec7bcc34581bc246a67ed599cf06b6211ac04f4315e88796350c4d4fa02cf20` |
