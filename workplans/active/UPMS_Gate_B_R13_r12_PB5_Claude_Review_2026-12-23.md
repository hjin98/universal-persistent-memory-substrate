# UPMS Gate B R13 r12 · PB5 · Claude review

23 December 2026 · SSDP 7.2.1, no `protocol_version` assigned · Subject: commit `2d14881` against `d52ce22`

Reviewer: Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code. Claude wrote most of the r12 text and the disposition. So this is an outside review of the code only.

## Verdict: NO-PASS, for one lost piece

**Row T14 is not met in the fixture.** One thing blocks it, and it is not the reading of messages:

- When the anchor hits its quota and the stop sample shows WAL above its full sub-budget, r12 asks for a row on the WAL line, 107. PB4 wrote that row. PB5 writes lines 106, 107 and 108 together. The change removed the step and its test, and the report does not say so (F-PB5-01).

The rest is good. The new way of reading faults works on a real PostgreSQL 16.15. All nine old findings are closed or are a named limit. The writers' own quota hits and write faults are told apart correctly. The repair of the blocking point is about five lines. I tried one in a copy and got the right row.

**No SERIOUS CHALLENGE.** The ratified rules are clear and can be built. Two questions of reading go to the integrator (F-PB5-01 and F-PB5-05).

## The old findings

| Finding | State | What I saw |
|---|---|---|
| F-PB4-01, quota hit recorded as write fault | **Closed** | Real server, stage statement, one page cut in half, at two places: qualification failure, and no later look at the scope. A short write followed by a quota text gives the quota class. |
| F-PB4-02, status files | **Closed** | Real server, checkpoint fails on `pg_xact`. The client sees only "checkpoint request failed". The log gives the signal and the row is asked for. |
| F-PB4-03, mismatch without a record | **Closed** | Both cases run through the real channel to the enrolled fixture ledger. |
| F-PB4-04, WAL overrun without a row | **Closed** | Both limits give a row on line 107 when they come first. |
| F-PB4-05, guards without a test | **Closed** for the twelve edits | From the author's logs: 16 edit runs, all caught, with nine controls. I did not repeat them. Other guards remain: F-PB5-07. |
| F-PB4-06, socket lock file | **Closed** | The row names `scope-sockets`. It carries no line number. |
| F-PB4-07, a later fault is silent | **Closed** by a note | The order can still turn round: F-PB5-02. |
| F-PB4-08, stored text as a message | **Closed** | Stored text gave no signal in the server log, the SQL fields or the restore output. |
| F-PB4-09, faults that are only logged | **Named limit** | `LOG` is now read. `WARNING` is not, and the report does not say that: F-PB5-08. |

## New findings

### F-PB5-01 · Medium · blocks · A quota hit is no longer attributed to WAL
- **Rule:** r12 §15: "an anchor or verifier quota hit is attributed by §5". §5: "The supervisor attributes an overrun from its samples and the stop observation." Only an overrun that it *cannot* attribute goes to lines 106 to 108 together.
- **Run:** quota hit, then a stop sample one block above 384 MiB, through the real channel to the enrolled ledger. PB5 writes `(106, 107, 108)`. PB4, same probe, writes `(107,)`.
- **Cause:** `quota_wal_line` and its test `test_T14_wal_attribution_uses_the_full_stopped_limit` are gone. The wire format still allows the row, but nothing sends it.
- **About the reading:** the disposition says that after an earlier fault a stop sample "adds a note, and the first attribution stays". That fits a second fault. It does not fit the first fault's own attribution, because §5 makes that attribution with the stop observation. PB2's review and disposition asked for exactly this step.
- **Kind and likelihood:** wrong record. The class is right and the row is wider than the truth, never milder. Rare: WAL must outrun the sampler. But §5 describes just this case.
- **Smallest repair:** if the class is the quota hit of the anchor and one of the stop faults is a WAL overrun, send line 107. Bring the test back. My trial of this gave `(107,)`, and the author's test of first and later faults still passed.

### F-PB5-02 · Low · does not block · A later mismatch can take the place of the first fault
- **Rule:** the disposition: "the first attribution stays". The report: "The first fault keeps the row and the hold."
- **Run:** quota hit, then the mode of `scope-anchor` changes before the stop. The ledger gets `verified_mismatch`. The quota hit is only a note on the error.
- **Cause:** the last step of the stop starts `pg_controldata` through the helper. The helper records its own refusal at once. The caller records the first fault only after that.
- **Kind and likelihood:** wrong order of record. PB4 did the same. Very rare, since it needs two separate faults within seconds. The attempt is held either way.
- **Smallest repair:** for the check after the stop, let the helper refuse without recording, and let the caller record in order. Or name it as a limit.

### F-PB5-03 · Low · does not block · A slow or missing server gives a "failed stop" row
- **Rule:** r12 §5: a stop that "does not reach positive stopped state fails qualification". It sets no time.
- **Runs:** (a) A plain timeout, then a server that stops cleanly after 11 seconds. The code waits 10. Row: qualification failure, lines 106 to 108. (b) The anchor was never started: the same row. (c) A restore is refused for a wrong address and the anchor stops in good order. The same call again gives the row, although the stop was proved. In PB4 none of these left a row.
- **Kind and likelihood:** a false or too strict record. **(a) is the most likely finding here in real use.** A busy disk causes both the first timeout and the slow stop. (b) and (c) need a wrong caller.
- **Smallest repair:** wait longer, with a bound that fits a shutdown checkpoint. Do not record a failed stop for a server that never started or whose stop was already proved. If not repaired, the owner must know that this row can mean "slow", not "too much space".

### F-PB5-04 · Low · does not block · A full shared memory is recorded as a quota hit
- **Rule:** r12 §5: the cluster quota covers lines 106 to 108. Shared memory lies outside every scope.
- **Run:** real server with the anchor's settings. After the UPMS migrations it already holds one extra 1 MiB segment in the host's shared memory. With that area full, PostgreSQL says `could not resize shared memory segment … No space left on device`, code `53100`. Row asked for: quota hit, lines 106 to 108.
- **Kind and likelihood:** false record, stricter than the truth. New in this round. Rare, but test runs on this host do use shared memory for temporary files.
- **Smallest repair:** leave out messages that name a shared memory segment, for the text and for the code. Or name it.

### F-PB5-05 · Low, for the integrator · A backend at its temporary file limit leaves no row
- **Text:** capacity r6 line 238: a writer that "exceeds its envelope" gets a qualification failure. Line 155 sets 640 MiB of live temporary files, enforced by `temp_file_limit`. "Enforce the applicable application limits as well."
- **Run:** real server with a small limit. An index build fails with code `53400`, `temporary file size exceeds temp_file_limit`. No signal, no row.
- **Kind and likelihood:** missing record, if the reading that gave WAL its row (F-PB4-04) also holds here. Older rounds did the same. Rare: the dump ceiling is 320 MiB.
- **Needed before binding:** decide. If yes, code `53400` with this message joins the signals, on line 108. If no, name it.

### F-PB5-06 · Low · does not block · The decrypted archive stays behind
- **Run:** a failed write during extraction. `archive.tar.zst` and `parts` are still there after the attempt has drained. The proof does run before anything is removed, which is right.
- **Point:** no product code removes the file. The report says the file is kept "until that proof runs". In truth it stays. r2 §11 wants the residue kept and charged, so the behaviour is right and the sentence is wrong. `parts` stayed behind before this round too. The next selection is refused while the folder exists.
- **Repair:** correct the sentence. Tell the owner that a held attempt leaves decrypted archive data on the scratch volume until an authorized clean-up.

### F-PB5-07 · Low · does not block · Guards that no runnable test covers
r12 §17 asks for a test for each guard. By reading, all of these work today. Of my 28 single edits, 12 were caught and 16 were not. The 16 touch 14 guards. Two of them matter little: a check for a line break inside a message, and the wording of a Unix socket fault. The other twelve are below.

| Area | Edit that went unnoticed |
|---|---|
| Stored text | A cut-off long log line forgets that it was cut; the restore reader looks beyond the first line; a message need not start with "could not"; text raised by a database function counts |
| Proof for a write fault | The check asks for no room at all; a quota error that is only the context of another error is missed |
| Stop | A log that did not drain counts as a good stop; a mismatch or WAL charge seen only after the stop is not recorded |
| Order | The helper tries to record a second fault; the later name replaces the first in the caller |
| Entry | A wrong address for the test restore is accepted |
| Restore output | The restore program's own signal is ignored. The native test may catch this; it could not run here. The server log covers it. |

The first, second and third rows matter most, because this round is built on them.

### F-PB5-08 · Info · Small limits to name
- **`WARNING` lines** are not read. PostgreSQL uses that level when it cannot write its relation cache file. A real quota hit there is lost unless another write fails too.
- **Text raised by a database function** can pass as a signal in the server log, if it starts with "could not" and ends with the system text. The SQL fields leave such text out; the log cannot. The migrations hold one such statement, and its text does not match.
- **A mismatch found while proving room** for a write fault is recorded as a quota hit, with the mismatch as a note. PB4 recorded the mismatch. Rare, and never milder.
- **The log reader needs** the default line prefix, a time zone made of letters and the default detail level. The launch sets UTC and the C locale, so this holds today. No check pins the prefix or the detail level.

## Answers to the questions

1. **Old findings.** All closed, or a rightly named limit. See the table.
2. **Detection.** No real space fault of the kinds I produced was missed: relation write, short write, status file, restore. I listed all system-error messages in the pinned program. Every one about writing files fits the rule. Missed: `WARNING` lines, and a last line without a line end, which can only be a torn line. Read wrongly: shared memory (F-PB5-04). Chunk borders: 400 random cuts, some with lines over 16 KiB, no difference. An indented stored line, a wrong process number and a hint between message and detail give no signal, as they should. Errors chained by cause or context are followed.
3. **Classification.** I found no quota hit recorded as a write fault. A write fault is claimed only by our own writers, after a check with the residue still in place. PostgreSQL faults are never write faults. That is stricter than r2 §11 and fits it, because room at that moment is not proved. No record is milder than the text. Wrong line: F-PB5-01. Rows for the socket and selection folders have the right scope and no line number.
4. **Order and completeness.** No path left two rows. A mismatch and a quota hit in one error give the mismatch row and a note. If the stop fails, the first fault keeps its row. If recording fails, the error says so, the ledger is unchanged and the attempt is held (the author's test, run here). If the helper is lost, no row is possible; the error says so. Exceptions: F-PB5-02 and F-PB5-05.
5. **Residue.** It stays, and nothing in the product removes it (F-PB5-06).
6. **Tests.** The new tests can fail for the right reason. Of my own 28 edits, 12 were caught, each by a fitting test. The gaps are in F-PB5-07. The change opens no writer that r12 holds. It touches no pinned file: all 14 pins in the owner tool match.
7. **Limits in the report.** True as far as they go, except the sentence in F-PB5-06 and the claim in F-PB5-02. The removed WAL attribution is missing.

**The integrator's readings.** Quota first and "no proof, no write fault": right. A row for a WAL overrun: right, from line 238 and §5. One row for each attempt: fair. "The first attribution stays": right for a second fault, wrong if used to drop the attribution of a quota hit.

## What the owner must know before binding part B

- T15 is open: real quotas, isolation between scopes, crash durability. Quota hits are imitated.
- F-PB2-08, the three points of F-PB3-06, and all holds that the report names.
- A fault while a cluster starts has no product caller that records it.
- One row for each attempt. Later faults live only as notes on the error, not in the ledger.
- A PostgreSQL disk-full error is always recorded as a qualification failure, never as a write fault.
- Decrypted archive data stays on the scratch volume after a held attempt.
- If not repaired: F-PB5-02 to F-PB5-05, and the points of F-PB5-08.

## The smallest work before asking again

1. F-PB5-01: about five lines and one test.
2. A decision on F-PB5-05.
3. F-PB5-02 to -04: repair or name. I advise repairing -03 (a).
4. Tests for the first three rows of F-PB5-07, and the two sentences in the report.

A check of that small change is enough. No new round on message reading is needed.

## What I ran

All runs used the reviewed files at low priority, at most four processes, next to other work.

| Run | Result here |
|---|---|
| `test_gateb_b3_glue` | 141 run. 7 native tests skipped, 2 tests blocked (6 errors), the rest OK |
| `test_gateb_b3_capacity` and `test_gateb_integration` together | 59 run. 4 capacity tests blocked (6 errors), the rest OK |
| Own probes through the real channel to the enrolled ledger | 6 tests, 14 cases. The same probes also ran on PB4 to compare. |
| Own probes with a real PostgreSQL 16.15 over TCP | Shared memory, temporary file limit, a real restore with a cut page, a failing status file, the stage statement at two cut points |
| Own reader probe | 14 fixed texts, 3 client errors, 400 random cuts |
| Own edits | 28 single edits, each in its own copy, and one control without effect, which passed. 12 caught, 16 not |

**Blocked** means that the sandbox forbids Unix sockets. That covers the native T14 case too. For those I rely on the integrator's run and the author's logs. The logs agree with the counts in the report.

## Not examined

- Real quota, ext4, mounts, LUKS, crash durability or reboot.
- Native clusters over Unix sockets. My stand-ins imitate `initdb`, `pg_controldata` and the postmaster behind the real helper.
- The author's 16 edit runs, the wide regression runs and their failures. I read their summaries only. The six failed retrieval subtests in one broad run have no known cause; the later full run should watch them.
- The parts of A and B that this round did not change. Archived workplans.

## Required answers

- **Material findings:** F-PB5-01 to F-PB5-08. I launched no agents.
- **Realized results or gate evidence:** yes. I ran and reviewed fixture results, and this review is gate evidence. I examined the whole change, the clauses named above, the logs and the runs above. "Not examined" lists the rest. I judged a result material if it could leave a required record, guard or row wrong, missing or without evidence, or admit something r12 refuses.
- **More than one variant:** one candidate was reviewed and nothing was selected for it. I ran PB4 as a comparison. I made 28 single edits, all chosen by reading: 25 first, then three more to sharpen or complete them. They ran against the T14 tests. The survivors of the first 25 ran again against the endpoint and helper tests; one was then caught. One trial repair for F-PB5-01 was made after I saw the result. The probe of the restore first ran on the wrong database and hit nothing; I corrected it. The status file probe first ran on a server that had just crashed and gave no usable result; I ran it again on a clean one. The first run of the ledger probes lost its printed output and was repeated. No held-out data applies.
- **Recorded tensions:** I relied on no D1 or D2 text. For r12, r2 §11 and capacity r6 I searched the active Gate B, owner and pilot-profile records in this copy for challenge numbers. The ones that touch these texts are the same as in the PB4 review: SC-B1-1, SC-R13A-1, SC-R13A1-1, SC-CAP-02, SC-R4-1, SC-R5-INIT and SC-RB1R34-1. I did not check the state of each one again. None changes a finding here. I could not reach archived workplans, the Git host's issues or owner conversations.

## Files reviewed

The six changed files have the hashes that the report states.

| File | SHA-256 |
|---|---|
| `src/upms/archive.py` | `69669d73552a949c1b39dcbe89f1e9aadbef11100d055453355fe30515cdcb04` |
| `src/upms/gateb_b3_capacity.py` | `8ff36d0f074e9e81cd124d22b6f4ad25ca82e59c311309e712752bdad30762c1` |
| `src/upms/gateb_b3_helper.py` | `eea11e2f1da1191b30f40c1fb8a541ef06970dff504897a271cda8ec2f048aa6` |
| `src/upms/gateb_b3_workload.py` | `8725b69ce9418ee0d2104fdd054907febb1f5bb07bcaf301bc13237e7af8ee95` |
| `tests/test_gateb_b3_capacity.py` | `9fcfdc29da4b5f00d5ecd0a77fb942962d6dd1c7f65378732f74a85e58672c46` |
| `tests/test_gateb_b3_glue.py` | `9af68d45ed617e8d76b516d040ab0fa08a25dda3451b404833087f7fb098a0be` |
| `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_PB5_2026-12-23.md` | `4fe7b34fb16d6cff3faca16822a617759fc4768f57d2f7a8b86b3913b4f51ac5` |
