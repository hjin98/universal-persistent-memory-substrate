# UPMS Gate B R13 r12 · PB2 · Claude review

23 December 2026 · SSDP 7.2.1, no `protocol_version` assigned · Subject: commit `df227a7` against `b772a33`

Reviewer: Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code. Claude wrote most of the r12 text. So this is an outside review of the code only. It is no independent opinion of r12.

## Verdict: NO-PASS for a fixture binding of part B

The round does what it set out to do in most places. Both PB1 R1 findings are closed for the cases they named. All holds are still in force. I found no path that admits, credits or deletes something r12 refuses.

Part B cannot be bound yet, for three reasons:

1. **Product behaviour that r12 requires in the fixture is missing.** The fit before writers covers only new folders, sockets and initializers (F-PB2-02). A hold stops the anchor only while a restore stream is open (F-PB2-03). The four fault classes have no records (F-PB2-04). The report says most of this itself.
2. **Two new checks refuse what r12 admits.** The physical fit charges data twice once it is on the disk (F-PB2-01). The recovery inventory fails at random when a database is running (F-PB2-05).
3. **Many new guards have no test that fails when they are removed** (F-PB2-06).

**No SERIOUS CHALLENGE.** r12 §5 says the physical proof charges each tree "at its hard block and inode limits". Capacity r6 line 228 says to avoid charging twice and to credit verified residents in their own line. The two fit together, so F-PB2-01 is a code defect and not a conflict in the text.

## Prior findings

| Finding | State | What I saw |
|---|---|---|
| F-PB1R1-01, a normal exit fails a good restore | **Closed for the reported case.** One much smaller window is left: F-PB2-07. | With a real PostgreSQL 16.15 whose clients connect and leave all the time, the old code refused 13,153 of 50,849 walks. The new code refused 0 of 5,957. The author's 20 native runs also show no refusal. |
| F-PB1R1-02, five checks without a test | **Closed** | All five have cases now. The author's logs show the edits caught. The returned-process case needs Unix sockets, so for that one I rely on the log. |

**Does the retry hide unreadable WAL, or delay a stop?** No to both. I used real processes:

| State of the database's child process | Result | Time |
|---|---|---|
| Alive and unreadable, one or three of them | Holds | 1.0 s |
| Exited, collected after 0.3 s, one or three of them | Passes | 0.3 s |
| Exited, not collected within 1.5 s | Holds | 1.0 s |

A stop is delayed by about one second at most for this reason. The drain and the wait before it are each limited to ten seconds, and the client has already been killed by then.

## Blocking findings

### F-PB2-01 · Medium · The physical fit charges data twice once it is written

- **Where:** `src/upms/gateb_b3_workload.py` 427–439, `require_scope_fit`.
- **Rule:** r12 §9.4, "incremental demand"; capacity r6 line 228.
- **Cause:** each call asks for room for the whole Verify plan, 7,552 MiB. It credits only the five empty scope folders. The free space it compares with has already gone down by everything written so far.
- **Failing case, run:** usable space from capacity r6, 7,947.44 MiB, so the spare room is 395.44 MiB. I put data in `scope-anchor` and in the free-space reading alike.

| Data already in the anchor scope | Room still needed | Room free | Code |
|---|---|---|---|
| 390 MiB | 7,162 MiB | 7,557 MiB | admits, all three clusters |
| 400 MiB | 7,152 MiB | 7,547 MiB | **refuses** `b3_scratch_capacity_unproved`, all three |
| 2,500 MiB | 5,052 MiB | 5,447 MiB | **refuses**, all three |

- **Effect:** it fails closed. The native test is far too small to show it. In today's fixed order the checks run while the clusters are nearly empty, so it is mostly hidden. It will refuse good attempts as soon as F-PB2-02 is repaired, because those checks run later.
- **Smallest repair:** subtract what each scope's own project view says is used, not only its root folder. I tried this in a copy. Every row above was then admitted, a plan 64 blocks short was still refused, and the T6 socket test passed.

### F-PB2-02 · Medium · Most writers and boundaries still have no fit

- **Rule:** r12 §9.4, "at each §B5 boundary and before each writer", with demand "through its worst authorized stop"; T6.
- **By reading, there is no fit:**
  - for the data scope of a running cluster. The three postmaster births check only the socket folder;
  - in `write_phase`, which every write phase passes;
  - before each anchor restore stream;
  - before `create_verifier_stage`;
  - before the anchor migration.
- **Smallest repair:** one call in `write_phase` and one before each postmaster birth and restore stream. Each takes the scope's hard limit less its current use as the demand. F-PB2-01 must be repaired first.

### F-PB2-03 · Medium · A hold outside the restore stream leaves the anchor running

- **Where:** `src/upms/archive.py` 1226–1290, `_test_restore`. The new stop is inside the `try` around the stream.
- **Rule:** r12 §5: the stop tail starts at "the first hold of any cause"; on a hold "stop the cluster". T14 asks for drain and stopped state.
- **Failing case, run** with the test module's own doubles, one hold at each place:

| Hold raised in | Stop tail started | Stop and readback |
|---|---|---|
| Stream; final boundary | yes | yes |
| Migration | **no** | **no** |
| First WAL sample, on entry to `AnchorPace` | **no** | **no** |
| Birth of the restore client | **no** | **no** |
| Check of the loaded cut | **no** | **no** |

- The first WAL sample matters most: a crossing there is a WAL failure by r12's own definition.
- **Effect:** the original refusal is kept, and the attempt's own drain still ends the processes later. What is missing is the stop-tail sample and the stopped-state proof.
- **Smallest repair:** move the stop into one handler around the whole of `_test_restore` after the launcher is known.

### F-PB2-04 · Medium · The four fault classes are not told apart

- **Rule:** r12 §15 with r2 §11; T14, "each with its own record".
- **By reading:** only a quota hit or a full disk while the helper makes a folder has its own name. The rest is missing:
  - a verified mismatch at a boundary gives the same reasons as an unproved check;
  - a quota hit inside a running PostgreSQL is not recognized;
  - no hit is attributed to a WAL, data or temporaries line, or to the cluster as a whole (r12 §5);
  - no class leaves a record. There are only refusal names and notes on the exception.
- **Smallest repair:** one small record type with the four classes, written where the hold is raised, and one attribution step that uses the last samples and the stop reading. When it cannot decide, it names the cluster's lines together, as §5 says.

### F-PB2-05 · Medium · The recovery inventory refuses at random while a database runs

- **Where:** `src/upms/gateb_recovery.py`, `_check_nested_names`, new in PB2. For `anchor-data` it now walks the whole PostgreSQL folder.
- **Rule:** r12 I-1, "admission outside scratch is unchanged"; I-6, routine checks keep their gates.
- **Failing case, run:** a real PostgreSQL 16.15 that creates and drops tables. 1,065 of 3,801 walks failed because a file vanished between listing and reading. The caller turns that into `recovery_copy_inventory_unproved`. An idle cluster gave 0 of 1,198. This is a heavy load, so the rate is not a forecast.
- **Effect:** every ordinary admission on an enrolled host takes this inventory. One that overlaps an attempt could be refused by chance. No installed attempt is permitted yet.
- **Smallest repair:** for `anchor-data` and `archive-selection`, look at the names in the folder itself and do not go deeper. Or let a name that vanished count as absent. Keep the full walk for the copy folders.

### F-PB2-06 · Medium · New guards without a test that fails when they are removed

r12 §17 asks for one per guard. I ran each edit below by itself, and then all of them together. All survived.

| Area | Edit that no test noticed |
|---|---|
| Physical fit, amounts | The held lines dropped: their blocks, or their inodes |
| Physical fit, amounts | The demand for a fresh data folder set to zero: blocks, or inodes |
| Physical fit, callers | The check removed at each of five places: postmaster start, `initdb`, `prepare_selection`, creation of the anchor or selection folder, and the second check after a full disk |
| Stop of a failed anchor | The deadline of the stop wait removed; the note "drain unproved" removed; the note "stopped state unproved" removed |
| Inventory | `anchor-data` and `archive-selection` not walked; no level below the first is looked at; the scope set of a role is not compared with the table |
| Entry modes | After a policy bind, an ordinary bind on the same entry is let through: after the owner mode, and after the supervisor mode |
| Entry modes | A supervisor policy request is let through on an entry bound in another mode |
| Entry modes | The owner policy route opens the scratch and scope pins |
| Entry pins | The device and mount check of the pins other than `live` removed |
| Nonce | The comparison of the scope reading with the bound readiness removed |

The native tests cannot run in my sandbox, so a native test could still notice one of the fit edits. The delivered native case does not fail for lack of space, so I do not expect it for a removed check.

By reading, the guards work in the code today.

**Smallest repair:** extend the T6 loop to the anchor, selection and initializer callers, with "exactly enough" and "one block or inode short" for the scope and for the disk. Add a deeper file under `anchor-data`, a stale readiness projection for the nonce, and an unproved drain and stop. Add an ordinary request after each policy mode.

## Findings that do not block

### F-PB2-07 · Low · One small exit window is left in the WAL sampler

- **Where:** `src/upms/gateb_b3_capacity.py`, `_unlinked_wal`, around `os.listdir(directory)`.
- **Case, run with a real process:** it is collected after its folder is opened and before the folder is listed. Linux then answers "not found". The code catches only "no such process", so a good sample holds.
- **How likely:** I forced it. Under constant churn it did not appear in 13,559 walks.
- **Smallest repair:** treat "not found" there like the "not found" at the open: check that the process is gone, then skip it.

### F-PB2-08 · Low · The mounted size is compared with itself

`require_scope_fit` builds the expected geometry from the same reading it then checks. r12 §9.4 asks for the *bound* totals. The scope limits do come from the table, so a wrong scope view still holds. The entry path compares with the storage record. The B-3 path should do so when its installed caller is written.

### Simplicity

- The physical plan's numbers for lines 112, 113, 115 and 116 are bare literals inside a method. Put them next to the scope table.
- The bind mode, `restricted_disposition` and the `restricted` flag say partly the same thing. Two of the three mode checks for the policy route are doubles of each other.

Neither needs a round of its own.

## Changed paths

| Path | Result |
|---|---|
| Admission on enrolled hosts (I-1) | Right. All operands go through the one classifier before any bind. The refusal reason for a scratch operand is now `scratch_target_unadmitted`, and it comes before `gate_b_enablement_closed`. |
| Readiness, 122 down to 21 readings | Sound. Each revalidation still makes one complete current proof, on the `live` pin, which every default session has. The other pins are joined to that proof and still checked for device and mount. The adapter uses the frozen result only after a revalidation. |
| Restricted observers (I-4) | Right. They open no scope pin. The mounted route holds when scopes exist. Modes cannot be mixed. |
| Nonce | Right, on all three scratch roles. It now also needs the version 2 record. That is stricter than before and lawful under r12 §9.3. |
| Root credit in the physical fit | Right for the five empty scope folders. Too little for later data: F-PB2-01. |
| Inventory, `Copy.scope`, conflicts | Right, in both directions and for all copy forms, except F-PB2-05. |
| Residue (r12 §13) | Right. An old entry in `scope-verifier` holds. |
| Migration (r12 §16) | Unchanged. No route retags or converts. |
| Faults | F-PB2-03 and F-PB2-04. |

## Holds

I checked each by reading. All are in force:
- the installed initializers, installed `setup`, `open` and restore;
- `verify-restore`;
- READER, which always ends in `reader_full_demand_unproved`;
- lines 112 and 113, spool and diag;
- line 115: nothing may share the verifier scope;
- a view that cannot discriminate;
- readiness resumption without a marker in the same boot.

The fixture runs both initializers, as the PB1 disposition allows.

## Acceptance table, parts A and B

**(a)** product behaviour missing that r12 requires in the fixture now. **(b)** test evidence missing for behaviour that exists. **(c)** held by r12 or an owner record.

| Row | Report | My view | Missing, class and deciding clause |
|---|---|---|---|
| A1, A2, A3, A4 | Met | Met | |
| A5 | Partly | Partly | **(b)** On an enrolled host without a marker: `action(PREPARE)` on a scratch target, by name. With a marker: an admitted scratch writer next to a refused one. **(c)** The B-3 caller: r12 O-8, "no installed caller exists". |
| A6 | Partly | Partly | **(b)** After each policy mode, an ordinary request and an action on the same entry refuse. Owner-first policy with scratch unmapped. No scope pin opens on the policy routes. |
| A7, A8 | Met | Met | |
| A9 | Partly | Partly | **(b)** One loop over the owner effects in C1 to C3 that shows each keeps its gate and admits no writer. |
| A10 | Partly | Partly | **(b)** The ordinary result and the sidecar result for a FIFO, a link, a device and an unattributed charge. Only the socket has them. |
| T3a, T3b | Met | Met | |
| T4 | Partly | Fixture part met | **(c)** The join of the version 2 record to an installed launch: O-8. |
| T5 | Partly | Partly | **(b)** A read trace of the supervisor. The r2 identity changes at the entry; only the inode generation is there now. |
| T6 | Partly | Partly | **(a)** F-PB2-01 and -02: §9.4. **(b)** F-PB2-06; accounting and enforcement off on this path. |
| T7 | Met | Met | |
| T8 | Partly | Partly | **(b)** The §8 negatives through `enroll`, which has only the populated scope. A deeper wrong name in `anchor-data`, if that walk stays. |
| T9 | Met | Met | |
| T10 | Partly | Fixture part met | **(c)** READER: owner package ratification §4. |
| T11 | Partly | Partly | **(b)** The folder after launch for each §11.1 row, and a full `scope-tmp`. **(c)** The installed launch: O-8. |
| T12 | Met | Met | For the connect and client half I rely on the author's log. |
| T13 | Partly | **Fixture part met** | `test_scoped_launch_rows_keep_cwd_and_probes_need_no_socket` leaves an entry in `scope-verifier`, sees `b3_scratch_in_use`, removes it and passes. **(c)** The installed verifier: §20. |
| T14 | Partly | **Mostly not met** | **(a)** F-PB2-03 and -04: §15, r2 §11, §5. **(b)** then a case for each class. |
| T15 | Not run | Not run | **(c)** §17, "separately authorized". |

I found no row that the report marks met and that is not.

## The smallest work before asking for a fixture binding

1. Physical fit: credit what each scope already holds (F-PB2-01).
2. Add the fit at the write phases, postmaster births and restore streams (F-PB2-02).
3. One stop handler around the whole anchor restore (F-PB2-03).
4. One record for each of the four fault classes, with attribution (F-PB2-04).
5. Stop the inventory from walking a live database (F-PB2-05).
6. The missing tests: F-PB2-06, and the (b) entries of A5, A6, A9, A10, T5, T8 and T11. Most are more cases in loops that exist.

Repair F-PB2-07 in the same change. It is a few lines.

**Can go to the owner as recorded limits:**
- T15;
- the installed parts of A5, T4, T10, T11 and T13;
- F-PB2-08, until the installed B-3 caller is written.

**Cannot go as a limit:** T6 and T14. r12 asks for both in the fixture, and no record holds them.

If the owner wants a smaller step, the (b) entries of A9 and A10 are the most honest ones to put forward as open evidence. That is the owner's choice, because r12 §17 asks for them.

## The report

Its facts hold where I checked them: all file hashes, the pins I compared, 20 native runs, a 44,008,452-byte dump in each of those 20 logs, 122 and 21 readiness readings, 33 caught edits, 1,876 tests without the L0 kit. It is open about T6 and T14. Three things are missing from it: F-PB2-01, F-PB2-05, and that its physical-fit test compares only with zero free space.

## What I ran

All runs used the reviewed files, at low priority, next to other work on the host.

| Module | Result here |
|---|---|
| `test_gateb_recovery` | 27, OK |
| `test_gateb_nonce` | 24, OK |
| `test_gateb_routing` | 69, OK |
| `test_gateb_upgrade` | 55, OK |
| `test_gateb_integration` | 49, OK |
| `test_gateb_owner` | 110, OK |
| `test_gateb_scope_a2` | 31 run. Two A10 tests blocked by the sandbox (10 errors), the rest OK |
| `test_gateb_b3_glue` | 118 run. 6 native tests skipped, 2 tests blocked (6 errors), the rest OK |
| `test_gateb_b3_capacity` | 4 run, all 4 blocked |

**Blocked** means that the sandbox forbids Unix sockets. The four affected tests outside `b3_capacity` are `test_A10_T7_adoption_and_readiness_are_separate`, `test_A10_surviving_postmaster_sidecar_keeps_ordinary_result`, `test_in_process_connect_checks_listener_then_checks_the_returned_peer` and `test_socket_and_lock_path_limits_apply_before_creation_and_connect`. For these, `b3_capacity` and the native cases, I read the author's logs, which show them OK.

On the delivered code I did not run the adapter, b0d, enablement, host, storage and L0 kit modules. The coordinator reports them OK on this code. Two early failed logs of the author, for the L0 kit and `b3_capacity`, come from the folder they ran in. The report explains both.

**Own probes:** the exit window (one forced, two under churn), unreadable and exited processes, the inventory walk over a real database, the physical fit with data on the disk, and a hold at six places of the anchor restore.

## My mutants

58 single edits. Each had its own copy of the tree with the tool's pin updated. The delivered code passed the same tests, apart from the blocked ones, which I did not count.

- **30 caught.** Sampler: 3 of 3. Endpoint and purpose check, stop request, readback, wait for the client, project view: 5 of 5. Nonce root check: 2 of 2. Inventory: 12 of 15, including the wrong-level rule per role and per mount root, nested sockets, `pg_hba.conf`, scope in obligations and both halves of the conflict check. Entry: 8 of 17, including the target check on both kinds of host, the current readiness proof, the restricted disposition and the reader's scope pin.
- **28 not caught.** The table under F-PB2-06 holds 21 of them. The other seven need no new test of their own:
  - three where another check should give the same answer: the emptiness of a fresh data folder, the nonce path (the inode check covers it), and the mount check inside the fit;
  - three single edits at the policy modes. For two, a second mode check still answers. The third is the same gap as the supervisor row in the table;
  - one that only makes the adapter take its own reading again.

I judged these seven by reading, not by a proof.

The single edits ran against a selection of tests: their own module, or for the entry the routing, enablement and upgrade modules, eight integration tests and one scope test. To check that no other test sees the 21 edits, I put all of them in one tree and ran twelve modules in full: adapter, b0d, enablement, host, storage, routing, upgrade, nonce, recovery, `b3_glue`, integration and `scope_a2`. Nothing failed except the tests that the sandbox blocks on the delivered code too. I stopped the owner module before its end; neither it nor the owner tool names an edited file. One tree with many edits could in principle hide an effect of one by another.

## Not examined

- Real quota, ext4, mounts, LUKS, crash or reboot.
- Native clusters over Unix sockets. I used PostgreSQL over TCP for two probes and the author's logs for the rest.
- The other modules in the author's campaign. I read counts from the logs only.
- The search repair (`8d7543a`), which lies in the same export range: `escalation.py`, `search.py` and their tests.
- Archived workplans, and other agents' notes.

## Required answers

- **Material findings:** F-PB2-01 to F-PB2-08. I launched no agents.
- **Realized results or gate evidence:** yes. I ran and reviewed fixture results, and this review is gate evidence. I examined the eleven changed product files, the changed tests of this round, the clauses named above, the logs and the runs above. "Not examined" lists the rest. I judged a result material if it could admit something r12 refuses, refuse something it admits, or leave a required guard or row without evidence.
- **More than one variant:** one candidate was reviewed and nothing was selected. The mutants were chosen by reading, before their results, for guards and callers that the author's list leaves out. After I saw that single edits to the policy modes are covered by a second check, I chose four more. The first mutant batch overlapped with a second one by my mistake, so I threw both away and ran them again. I ran the 21 surviving edits once more in one tree, to check my choice of tests. I stopped later batches twice and reran the unfinished edits; five results (inventory) come from the finished logs of a stopped batch. I tried one repair, for F-PB2-01, in one form, with a looser and then a tighter shortage case. The exit window was tried in two churn setups and one forced one. No held-out data applies.
- **Recorded tensions:** I relied on no D1 or D2 text. For r12, r2, r7 and capacity r6, I searched the active Gate B records in this copy for "SERIOUS CHALLENGE". The ones that touch these texts are SC-B1-1 (Sol's r12 review says r12 resolves it), SC-R13A-1 (answered by r7), SC-R13A1-1 (answered by Erratum 1), the backing challenge of the A1 R2 report (classed as a code defect and repaired), SC-R4-1 and SC-R5-INIT (owner decisions D1 and D2), and the PB1 report's challenge on the lock name (withdrawn in the PB1 disposition). None bears on a finding here. I report these entries and do not close them. I could not reach archived workplans, the Git host's issues or owner conversations.

## Files reviewed

| File | SHA-256 |
|---|---|
| `src/upms/gateb_adapter.py` | `67d6d23fa034ab9ea72eafc88fdfdf6f744e39a4f6376ef31e2c23859d6b8b9b` |
| `src/upms/gateb_b3_capacity.py` | `1a09a0837a1779ab11c1a1b08009f7e83267fd0d578049f07fce56651408f820` |
| `src/upms/gateb_b3_glue.py` | `0df55746ebbaf08cbb04234efd490a3d3cf1770e9e56db7cfbc7d1e2e1ac6e17` |
| `src/upms/gateb_b3_helper.py` | `e141ef862b63d543490e5f02f7bfd6e954d62d6e0d3d7471bc3ce8a81d44f7e8` |
| `src/upms/gateb_b3_workload.py` | `56d93f95ab8220b2faf1932f4e8a240adc962dc3bc432f020ddad8a889ea511d` |
| `src/upms/gateb_entry.py` | `ed5cf9b88c6486675dd1200abc7b33eabd6e3731bca2eebbf80648060270aa80` |
| `src/upms/gateb_host.py` | `b64ddfdcbf3ccd6e8c4e035e462e2cfb0fa3ae33c4b4744d625660a9892d8d50` |
| `src/upms/gateb_nonce.py` | `072537595f2df36dfbd834c20f78f1363e7e4699124ee03ea97d1aebb3422fb6` |
| `src/upms/gateb_recovery.py` | `68751420781004fae2d5084013cfd95ef5395790f4610cc9c0380a38376e079a` |
| `src/upms/archive.py` | `68a76f8b48aa90781917614836ee8ea3ecd1f723a6bf53382a8bc249e2f7074a` |
| `ops-draft/upms-luks.sh` | `ac52112faff0878894ee4f6a792e20d2590e58f19aef10e50c7aa65902677103` |
| `tests/test_gateb_b3_glue.py` | `38797b4acaee43e08efe967c5ad5c626e31a3736abe5e89332c9b1dffb36084c` |
| `tests/test_gateb_integration.py` | `b535580d783f6be191f036b56f8dbb097ed62532e4217f6566ad52e804aba8b6` |
| `tests/test_gateb_nonce.py` | `eab4e2cbea64ad43125b2c4540dcbdfe5dc1e2114ae74ad489ab6dba7d588b75` |
| `tests/test_gateb_recovery.py` | `94fe33367faedf12b950c23e845865e4e78c261bde756adaf4efd7ef6350372e` |
| `tests/test_gateb_routing.py` | `d7d2d6789c01ec972ea8a41ed28a30d2140071c22071d6c4403f42270c89eab2` |
| `tests/test_gateb_scope_a2.py` | `477feb480c031bc51b88456a2681628b25847e078bdb7a981675c65ee23f19e5` |
| `tests/test_gateb_upgrade.py` | `d35d7f0b385faef3b7b391975e3a6a032174ffc2fa44466f9c380ae599dd3cca` |
