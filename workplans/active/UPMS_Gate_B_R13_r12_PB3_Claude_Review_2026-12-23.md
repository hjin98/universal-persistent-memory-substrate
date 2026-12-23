# UPMS Gate B R13 r12 · PB3 · Claude review

23 December 2026 · SSDP 7.2.1, no `protocol_version` assigned · Subject: commit `1379dd8` against `b8adfb8`

Reviewer: Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code. Claude wrote most of the r12 text. So this is an outside review of the code only. It is no independent opinion of r12.

## Verdict: NO-PASS for a fixture binding of part B

This round repairs most of what PB2 found. Six of the eight findings are closed, and F-PB2-08 is recorded as a limit. Every row except T14 and T15 is met in the fixture. All holds are in force. I found no path that admits, credits or deletes something r12 refuses.

**One row keeps part B from being bound: T14, the fault classes.** Three findings block it:

1. A quota hit inside PostgreSQL can lose its class and its record. This includes the crash that r12 §5 describes (F-PB3-01).
2. A verified mismatch is recorded only at some of the places that find it (F-PB3-02).
3. No test follows a fault from the place that raises it to its ledger row. 23 of my edits in this new code went unnoticed (F-PB3-03).

All three fail closed. The attempt still holds, and nothing is released or published. What is missing is the record that r12 §15 and T14 ask for. In one case the verifier cluster also keeps running until the attempt drains.

**No SERIOUS CHALLENGE.** The ratified text is clear on each point here. The repairs are small and stay inside D4.

## Prior findings

| Finding | State | What I saw |
|---|---|---|
| F-PB2-01, data charged twice | **Closed** | I put 0 to 2,500 MiB into the anchor scope, 390 and 400 MiB among them. Every case that fits is admitted, for all three clusters. With data present, a plan that is one block short is refused each time. I made three edits to the amounts and removed the helper's check. All four were caught. |
| F-PB2-02, writers without a fit | **Closed** | By reading, the fit now runs at every write phase, postmaster birth, data folder, initializer, selection folder and restore birth. |
| F-PB2-03, holds outside the stream | **Closed** | One handler covers the whole anchor restore. The first error survives. The drain and the stop each have a ten-second limit. |
| F-PB2-04, four fault classes | **Partly** | The four classes exist, and a record can be written. It works on an enrolled fixture host: the policy chain and the owner files stay as they were, and the later upgrade steps give the same results with and without the extra row. Open: F-PB3-01 to -03. |
| F-PB2-05, inventory of a running database | **Closed** | A real PostgreSQL 16.15 created and dropped tables and databases all the time. The new walk refused 0 of 4,845. The old strict walk, as a control, refused many. Copy names are checked before the lookup, so a vanished name cannot hide one. |
| F-PB2-06, 21 guards without a test | **Closed** | The author's logs show each edit caught. I did not repeat the 21. My own edits to the amounts and the callers were caught too. Some smaller edits to the walk were not (F-PB3-07). |
| F-PB2-07, small exit window | **Closed** | The process must be gone before the sample goes on. The new test passed here. 3,715 samples over connecting and leaving clients gave no refusal. |
| F-PB2-08, mounted size compared with itself | **Recorded limit** | Unchanged, as the disposition says. |

## Blocking findings

### F-PB3-01 · Medium · A quota hit inside PostgreSQL can lose its class and its record

- **Rule:** r2 §11, "Admitted writer hits its hard limit … Record a qualification failure". r12 §5: "A failed WAL write there can make PostgreSQL panic". T14: "each with its own record", with "positive drain and stopped state wherever an admitted failure requires them".

**Case A: another error number hides the quota message.**
- **Where:** `gateb_b3_helper.py` 752–768, `writer_fault`. It takes the first error number it finds in the exception chain. It asks the PostgreSQL output only if there is none.
- **Run:** the anchor is dead, and its last message is a quota hit. My probe supplied that message, because no quota exists here. The next WAL sample meets the dead process. Linux answers "permission denied" while the process is not yet collected, and "not found" after that. I saw the first answer with a real crashed PostgreSQL too.
- **Result:** `b3_anchor_wal_inventory_unproved`, no class, **no ledger request**. The same case without that error number gives the quota class.
- **When:** it is a race. If the restore client notices the closed connection first, the class is right.

**Case B: some PostgreSQL messages are not recognized.**
- **Where:** `_postgres_errno`, 191–202.

| Message | Recognized |
|---|---|
| `could not create file …: Disk quota exceeded` | yes |
| `could not create directory "base/16384": Disk quota exceeded` | **no** |
| `could not create archive status file …: Disk quota exceeded` | **no** |
| `could not extend file …: wrote only 4096 of 8192 bytes at block …` | **no** |
| `could not write block … in file …: wrote only …` | **no** |

- All of these are in the pinned program. I got the third unrecognized form from a real server by limiting its file size so that a page was cut in half. PostgreSQL gives it SQLSTATE 53100, "disk full". Pages have 8 KiB and quota blocks 4 KiB, so a quota can end in the middle of a page.
- **Run:** `CREATE DATABASE` for the verifier stage meets the first unrecognized message. Result: `b3_verifier_stage_completion_unproved`, **no stop of the verifier, no record**. With the recognized message, the same case stops the verifier and records.

**Smallest repair:**
- In the chain, let only the quota and the disk-full number count. Then ask the PostgreSQL output.
- Add the two missing file forms.
- A short write names no cause. Send it through the capacity check: with the scope full it is a quota hit, otherwise it follows the disk-full path.

### F-PB3-02 · Medium · A verified mismatch is recorded only at some places

- **Rule:** r2 §11, "Verified mismatch at a §B5 boundary (changed inode, ID, flag, limit, owner or mode …)": "Record the observation for the owner."
- **Cause:** the fit turns a mismatch into the class `b3_scratch_boundary_mismatch`. Other checks raise the same mismatch under another name, and `record_fault` drops every name that is no class, without a note.

| Mode of the scope folder changed | Result | Record |
|---|---|---|
| Anchor scope, before the restore phase | `b3_scratch_boundary_mismatch` | yes |
| Anchor scope, after the first dump is loaded | `b3_anchor_wal_inventory_unproved` | **none** |
| Selection scope, at the write phase | `b3_scratch_boundary_mismatch` | yes |
| Selection scope, before `archive.validate` | `b0d_pin_unproved` | **none** |

- The second row happens because the WAL sample looks first. The fourth happens because `archive.validate` (1077) checks the folder before it enters the write phase.
- By reading, the same loss exists in `connect` and `_check_tmp`. In the process that holds the keys, a mismatch found on a received folder becomes `b3_helper_lost`.
- **Smallest repair:** in `record_fault` and in the restore handler, look through the exception chain for `ScratchMismatch`. If it is there, use the mismatch class. In `archive.validate`, enter the write phase first.

### F-PB3-03 · Medium · The path from a fault to its record has no test

- **Rule:** r12 §17, each guard has an edit that a test catches; T14.
- **What the tests do:** the ledger test calls the last function directly. The restore and verifier tests replace the recording step by a stand-in. Nothing joins them. Two methods, `quota_wal_line` and the real `stopped_boundary`, are never called by a test.
- **Not noticed,** each edit by itself:

| Area | Edit |
|---|---|
| Recording | The helper does not learn its instance name; it ignores the record request; it does not record its own faults; the anchor handler does not record |
| Binding | The check of attempt and phase removed; the check of the external filesystem removed |
| Class | A mismatch in the helper keeps its raw name; a wrong scope limit is called "unproved"; a quota hit in the selection is not classified; the output of the restore client is not used |
| After a fault | The helper does not remember the fault; it launches again; it calls itself healthy; the next write phase is let through; a failed append is reported as recorded |
| Attribution | Line 107 is never named; it is named without evidence; the handler does not ask for it; the last sample after the stop is taken as if the cluster still ran |
| Scope and order | A mismatch loses the scope it was found in; a fault can be recorded twice; a cluster fault is recorded before the stop |

- That is 23 edits, counting two places for the next write phase. The report says that a failed append leaves "the helper held", and that a sample over the line "proves line 107". By my probe the first is true today. No test shows either.
- **Smallest repair:** one test on an enrolled fixture host that uses the real channel and the real recording function. It raises one fault of each class, reads the row, then asks for a launch, a health answer and a write phase. One more run lets the append fail. Add one small test of `quota_wal_line` at, above and below the line, and one of the sample after the stop.

## Findings that do not block

### F-PB3-04 · Low · A record can name the wrong scope
`write_phase("custody")` checks the whole disk. When that fails, the row says `scope-selection` (`gateb_b3_helper.py` 996). Any physical misfit is charged to the scope that happened to ask. **Repair:** allow a row with no scope, for the disk as a whole.

### F-PB3-05 · Low · One fault can leave two rows
After a recorded fault, the next restore enters its phase, gets the old reason again, and asks for a second row, now for `scope-anchor`. The helper accepts it. **Repair:** mark the repeated refusal as already recorded.

### F-PB3-06 · Low, recorded limit · The new row is unknown to the protocol model
Contract §B6.3 makes `gateb_protocol.py` the home of the ledger's records. It has no `scratch_fault`. This does no harm in the fixture. Three points belong to the installed caller (O-8):
- the caller must pass the attempt as the model's number. For another name, such as the fixture's `death`, the row is refused;
- a row written while a phase intent is pending makes the model hold with `phase_intent_prefix_unproved`. I ran this on the model only. I know no path that does it today;
- the space reserved for the ledger must count this row. Capacity r6 asks for "every remaining lawful normal record" at READER, which is held.

### F-PB3-07 · Low · Small gaps in the tests of the fit and the walk
Six more edits went unnoticed: the scope check for a phase that names no scope; the refusal for a scope with nothing left after a full disk; the three attempts reduced to one; the case that a folder has become a file; and the two checks that a folder replaced *inside a copy* holds. By reading, all six work today. In the copy folders, a vanished file is tested.

## Changed behaviour

| Subject | Result |
|---|---|
| Credit in the physical fit | Right for blocks and inodes, in all five scopes. Unrelated entries at the mount root get no credit. |
| Cost and races of the fit | A handful of reads per call. A cluster that writes during the check can only make it refuse. |
| Stop handler | The first error survives. A second stop is harmless. If the stop cannot be proved, a note says so and the last sample is left out. |
| Fault classes | I found no case where a wrong class is recorded, only missing ones. No policy or owner file is written. |
| Inventory | Right. No copy form and no wrong root is missed. |
| WAL exit window | Right. |
| Removed policy check | A true duplicate. Its only caller checks the mode first. |

**The author's equivalences.** I agree with all five, by reading, on the routes the report names: the second emptiness check, the nonce path, the single policy gate, the adapter's second reading and the `Held` catch.

## Holds

I checked each by reading. All are in force: the installed initializers, installed `setup`, `open`, teardown and restore; `verify-restore`; READER, which ends in `reader_full_demand_unproved`; lines 112 and 113; spool and diag; line 115; a view that cannot discriminate; and readiness resumption without a marker in the same boot.

## Acceptance table, parts A and B

| Row | Report | My view |
|---|---|---|
| A1 to A4 | Met | Agree |
| A5, A6 | Met | Agree. The missing cases of PB2 are there. |
| A7, A8 | Met | Agree |
| A9, A10 | Met | Agree. For the A10 cases with Unix sockets I rely on the author's log. |
| T3a, T3b, T4 | Met | Agree |
| T5 | Met | Agree |
| T6 | Met | Agree, with F-PB2-08 as limit. F-PB3-07 is small. |
| T7 | Met | Agree |
| T8 | Met | Agree |
| T9, T10 | Met | Agree. Native restores: the author's logs. |
| T11, T12, T13 | Met | Agree. Working folders and sockets of native runs: the author's logs. |
| T14 | Met | **Not met.** F-PB3-01, -02 and -03. |
| T15 | Not run | Agree. Held by r12 §17. |

**Limits.** The report names them well. Add the three points of F-PB3-06, and say that a quota hit is only imitated by messages and error numbers until T15.

## The smallest work before asking again

1. F-PB3-01 and F-PB3-02. Both are a few lines in `writer_fault`, `_postgres_errno`, `record_fault` and `archive.validate`.
2. The joined test and the small attribution tests of F-PB3-03.
3. F-PB3-04 and -05 in the same change.

T14 cannot go to the owner as a limit unless the owner wants that. r12 asks for it in the fixture, and no record holds it.

## The report

Its facts hold where I checked them: file hashes, the two pins it rebound, 39 caught edits, the counts in the run table, and ten native runs on the delivered code with 20 restores and dumps of 44,008,452 bytes. It is open about failed and early runs. Two things are missing: the message forms and the masked error of F-PB3-01, and the untested path of F-PB3-03.

## What I ran

All runs used the reviewed files, at low priority, next to other work on the host.

| Module | Result here |
|---|---|
| `test_gateb_recovery` | 29, OK, with a real PostgreSQL |
| `test_gateb_nonce` | 24, OK |
| `test_gateb_routing` | 69, OK |
| `test_gateb_upgrade` | 55, OK |
| `test_gateb_integration` | 52, OK |
| `test_gateb_b3_glue` | 126 run. 6 native tests skipped, 2 tests blocked (6 errors), the rest OK |
| `test_gateb_b3_capacity` | 6 run. 4 blocked (6 errors), 2 OK |
| `test_gateb_scope_a2` | 36 run. 2 A10 tests blocked (10 errors), the rest OK |

**Blocked** means that the sandbox forbids Unix sockets. For the blocked and the native cases I read the author's logs, which show them OK.

**Own probes:**
- the quota messages against the parser, and one short write from a real server;
- a dead anchor, collected and not collected, through the whole restore handler, and a real crashed PostgreSQL under the WAL sampler;
- a changed scope folder at four places;
- a fault through the real helper channel with a failing append. The refusal carries the note `b3_scratch_fault_record_unproved`. After it, launches, the health answer and write phases are refused, and the drain works;
- a fault row on an enrolled host, then seven upgrade commands, with and without the row: the same results;
- the physical fit with data on the disk;
- the inventory walk and the WAL sampler over a busy PostgreSQL.

## My mutants

43 single edits. Each had its own copy of the tree with the tool's pin updated. They ran against the module of the edited code: `b3_glue`, `b3_capacity`, `recovery`, or the ledger test of `integration`. Results of tests that the sandbox blocks were not counted.

- **14 caught:** the held lines in blocks and in inodes, the credit, the fit in the helper and in the write phase, the temp sink check, the anchor's stop tail and stop, the verifier's stop and its trigger, the use of the PostgreSQL output, the mismatch type, and two in the walk.
- **29 not caught:** 23 under F-PB3-03 and six under F-PB3-07.

I searched all tests for the names of the edited functions. No other module uses the fault path. The native and blocked tests raise no such fault in the logs I read, so I do not expect them to catch these edits. I could not run them.

## Not examined

- Real quota, ext4, mounts, LUKS, crash durability or reboot.
- Native clusters over Unix sockets. I used PostgreSQL over TCP, and the author's logs for the rest.
- On this code I did not run the owner, adapter, b0d, enablement, host, storage, archive, backup and L0 kit modules. I read counts from the author's logs only. The nine L0 kit failures come from the export folder.
- The author's 39 edits. I read their logs and did not repeat them.
- Archived workplans, and other agents' notes.

## Required answers

- **Material findings:** F-PB3-01 to F-PB3-07. I launched no agents.
- **Realized results or gate evidence:** yes. I ran and reviewed fixture results, and this review is gate evidence. I examined the changed product files, the changed tests of this round, the clauses named above, the logs and the runs above. "Not examined" lists the rest. I judged a result material if it could admit something r12 refuses, refuse something it admits, or leave a required record, guard or row without evidence.
- **More than one variant:** one candidate was reviewed and nothing was selected. The 43 edits were chosen by reading. I chose 28 first, for the new fault path, the fit and the walk. After I saw that most of them went unnoticed, I added 15: seven to test that result from other sides, and eight in areas where I expected the tests to work. Two of my batches overlapped and deleted each other's trees. I threw the results of those 13 edits away and ran them again, with one that had not run yet. Some probes needed corrected inputs before they reached the case: a missing lock, a project ID change that the fixture cannot show, and a PostgreSQL that would not start under a small file limit. No held-out data applies.
- **Recorded tensions:** I relied on no D1 or D2 text. For r12, r2, r7 with Erratum 1 and capacity r6, I searched the active Gate B records in this copy for "SERIOUS CHALLENGE" and for challenge numbers. The ones that touch these texts are SC-B1-1 (the ratification record says r12 answers it, and that it closes for implementation when a reviewed implementation is bound), SC-R13A-1 (answered by r7), SC-R13A1-1 (upheld and answered by Erratum 1), SC-CAP-02 (capacity r6 carries it, on the timing of evidence at READER; READER is held), SC-R4-1 and SC-R5-INIT (carried; the initializers are held), and SC-RB1R34-1 (instance layout; the ratification record does not cover it). None changes a finding here. I report these entries and do not close them. I could not reach archived workplans, the Git host's issues or owner conversations.

## Files reviewed

| File | SHA-256 |
|---|---|
| `src/upms/archive.py` | `4d04154283905570a05768652d0c3c7ae17a1450a8a16fb98ed403c65c8a487c` |
| `src/upms/gateb_adapter.py` | `67d6d23fa034ab9ea72eafc88fdfdf6f744e39a4f6376ef31e2c23859d6b8b9b` |
| `src/upms/gateb_b0d_launch.py` | `bacdc82c58e9b8dd2deb8602c14c49eaebad0053700cd7c9b2d8ea217b74897a` |
| `src/upms/gateb_b3_capacity.py` | `b623f3c8c34e2d4fc1467b63575bd37edd35d71a7a30a92fd16c2e1cd9b80416` |
| `src/upms/gateb_b3_glue.py` | `6af9218d745bf43613b9e8736dc41a7493251c5003b84a2ac372f3539c534932` |
| `src/upms/gateb_b3_helper.py` | `d12c69df79b797dfa5008bad13239ffc3aa0a15346480b8213ee8ad819c585a3` |
| `src/upms/gateb_b3_workload.py` | `3b347462383850c3b60d52eb959eb7fe8ea0fae83488ab87d084495264bce346` |
| `src/upms/gateb_entry.py` | `2fb3f97a6867d6cfc091e4a29c312e7e9ecad5eb2cdff95c60fd7ba7124201f3` |
| `src/upms/gateb_host.py` | `b64ddfdcbf3ccd6e8c4e035e462e2cfb0fa3ae33c4b4744d625660a9892d8d50` |
| `src/upms/gateb_nonce.py` | `072537595f2df36dfbd834c20f78f1363e7e4699124ee03ea97d1aebb3422fb6` |
| `src/upms/gateb_recovery.py` | `e90c750eb0111090a082820513d8fc3f7475e0aa5ecc1ea54e882872a7acd801` |
| `src/upms/gateb_scratch.py` | `6cec726a06d38b2d17e14e391b8aee0c68ab14b9e148f735995173442abc6877` |
| `ops-draft/upms-luks.sh` | `09eae708921c2bdf80775d87e8eba5c9fa19b27d63013a8ae32dcf337c7b2b4c` |
| `tests/test_gateb_b3_capacity.py` | `8bbd24292a905dcb6460c80428466a9aace8ed717c6ac12577f18694353b752a` |
| `tests/test_gateb_b3_glue.py` | `ee607b172232bfa39e39d50031e4f71ae0b49cb71a020c15dab9cb69adbed58c` |
| `tests/test_gateb_integration.py` | `3007b64d5dbf14259aba7b91a7c0b93a4523625552eba6fd923dc79fef0c00a4` |
| `tests/test_gateb_nonce.py` | `ea7476bd208cdd01eb313b003fdc8896a2c76d95a959f0b8bb447f270972b232` |
| `tests/test_gateb_recovery.py` | `1592fa6e42d1e66e87f7cb2f1ebf5f0f1a70efadacfc32896520b3d48a0719cd` |
| `tests/test_gateb_routing.py` | `d7d2d6789c01ec972ea8a41ed28a30d2140071c22071d6c4403f42270c89eab2` |
| `tests/test_gateb_scope_a2.py` | `c04d40e5f7335d356eda5ff622ece402960596c6b0da22d4806f3dd5a7d0da6a` |
| `tests/test_gateb_upgrade.py` | `d35d7f0b385faef3b7b391975e3a6a032174ffc2fa44466f9c380ae599dd3cca` |
