# UPMS Gate B R13 r12 · PB1 R1 · Claude delta review

23 December 2026 · SSDP 7.2.1, no `protocol_version` assigned · Reviewer: Claude (Opus 5.6) · Subject: commit `f276f34` against the PB1 export `ad3ebde`, author GPT-6.2 Sol

## Verdict: NO-PASS, for one new defect and a few missing tests

All six findings are repaired in the sense the ratified text asks for. I found no state in which the new code admits something r12 refuses.

The repair of F-PB1-02 brought a new fault. The WAL sampler refuses when a database process is just exiting. That is the normal state right after a good restore, so good restores can fail at random (F-PB1R1-01). The repair is about ten lines, and I tried one that works.

Five new or repaired checks also have no test that fails when they are broken (F-PB1R1-02).

No SERIOUS CHALLENGE to r12. Installed paths stay held.

## Prior findings

| Finding | State | Code | Test, and what I saw |
|---|---|---|---|
| F-PB1-01, socket length | **Closed** | `gateb_b3_workload.py` 418–419 | `test_socket_and_lock_path_limits_apply_before_creation_and_connect`. On source, anchor and verifier, 107 passes and 108 refuses for creation and for the server arguments; this part ran for real. The connect and child-client part ran here only with a socket double. My edits to 106, 108 and a 107-byte lock limit were all caught. The 1,023 limit on the lock can never be reached, because the lock is always five bytes longer than a socket capped at 107. |
| F-PB1-02, deleted WAL still open | **Closed for the rule; new defect F-PB1R1-01** | `gateb_b3_capacity.py` 61–97, 193–194 | `test_anchor_wal_counts_open_deleted_inodes_and_holds_if_unreadable`. I made deleted, still open files in `pg_wal`, `archive_status` and `summaries`: each was counted. |
| F-PB1-03, initializers in the fixture | **Closed** | `gateb_b3_helper.py` 208–260 | The hold is gone, the trust-walk refusal test is back and passed here. The native test has no skip marker and matches the new layout. It cannot run in my sandbox; I rely on the author's log for it. |
| F-PB1-04, guards without a test | **Closed for every group in the table** | as listed there | The author's 38 edits cover each group. I sampled seven of its logs and the control run and made my own edits on the same guards. One neighbour is still open: the process ID after a connect (F-PB1R1-02). |
| F-PB1-05, T6 | **Closed** | none | The report says "partly met" and names PB2 as owner of the per-scope fit before each writer. |
| F-PB1-06, query cancel | **Closed** | `gateb_b3_capacity.py` 52–58, `gateb_b3_helper.py` 673 | Both cancel routes check the peer first. A failed check skips the cancel and keeps the original refusal. Three edits of mine (wrong order, escaping refusal, wrong process) were caught. |

## The disposition

It is right against the ratified text. Its three quotations about the initializer hold are accurate. r12 §§11.1 and 20 say the initializers "stay" held, the B-3 r8 text of that hold describes the fixture running both, and the owner's record speaks of the "installed initializer path". The code keeps this apart: `start_public_helper` refuses anything but a bound fixture, and no installed caller exists.

## New findings

### F-PB1R1-01 · Medium · A good anchor restore can fail because a database process is exiting

- **Where:** `src/upms/gateb_b3_capacity.py` 70–77. The first caller hit is `archive.py` 1267, `pace.boundary()` right after `pg_restore` ends.
- **Cause:** when a process exits, Linux first gives its `/proc/<pid>/fd` folder to root. Until PostgreSQL collects the process, opening that folder gives "permission denied". The code expects "not found" and holds with `b3_anchor_wal_inventory_unproved`. The test models an exit as "no such process" during the listing, so it does not show this.
- **Case:** `pg_restore` ends well. Its database process is still exiting. The end-of-restore sample refuses, and the attempt fails.
- **Reproduced:** yes, with PostgreSQL 16.15, the anchor settings, real `pg_restore`, and the product's `child_output`, helper channel and `AnchorPace`:

| Setup | Refused |
|---|---|
| PB1 R1, 8 MB dump | 23 of 25 |
| PB1 R1, 40 MB dump | 25 of 25 |
| Same, with the deleted-file scan switched off, 8 MB dump | 0 of 25 |
| PB1 R1 with 0.95 ms added, 8 / 20 / 40 MB dump | 0 of 40 / 1 of 15 / 4 of 55 |

- **How to read this:** my setup used TCP and left out the pin checks, which take about 0.95 ms before the scan. The last row puts that time back and is the fairest estimate: rare on small restores, a few percent on larger ones. That also fits the author's native runs, which used 14 MB and never hit it. The true rate needs a native run.
- **Effect:** it fails closed, so no bad result is accepted. But it stops a valid upgrade attempt at random, and in a stop tail it can add a false WAL note to the real cause.
- **Repair:** when opening a member's folder gives "permission denied", try again for a short fixed time. If the process is gone, skip it; its files are closed. If the refusal lasts, hold as now. With a one-second limit the 8 MB case passed 25 of 25 and the four WAL and cancel tests still passed. Add a test with a real child that has exited but is collected a little later.

### F-PB1R1-02 · Low · Five checks can be broken without a failing test

- **Rule:** r12 §17, each guard has a single edit that a test catches.
- **Reproduced:** each edit survived the whole `test_gateb_b3_glue` and `test_gateb_b0d` modules (165 tests, 6 skipped).

| Edit that survived | Where | Smallest repair |
|---|---|---|
| Deleted files in `archive_status` and `summaries` are ignored | `gateb_b3_capacity.py` 68 | Hold a deleted file open in each folder |
| "Permission denied" on one descriptor is ignored | same, 86 | Deny one descriptor in the existing case |
| "Permission denied" while listing descriptors is ignored | same, 81 | Same, for the listing |
| The archive route passes no process ID to the sampler, so every restore would hold | `archive.py` 1255 | Check the argument in `test_failed_anchor_restore_takes_stop_sample_before_success_boundary` |
| The process ID after an in-process connect is not compared (r12 §10.3 asks for ID and user) | `gateb_b3_workload.py` 460 | Return a wrong process ID in the case that already returns a wrong user |

By reading and by my probes, all five work in the code today.

## States I tried that did not break it

- A name that itself ends in " (deleted)" is counted.
- The scan compares folder names as text, so a folder reached through a symbolic link would count nothing. This cannot happen: `_fixture` and the pin walk refuse such roots.
- A file held only by a grandchild is not seen. PostgreSQL starts its processes directly from the postmaster, and the anchor runs no archive command.
- The kernel warns that the list of children may leave out a live one while others exit. In 648,185 reads under constant churn it never did.
- Cancelling a restore halfway and sampling at once: 60 of 60 passed.

## Changes to existing tests

None is weakened.
- The length test no longer asserts the wrong 103-byte refusal and now reaches all four uses.
- The cancel tests ask for more than before. A shorter wait in one of them only bounds the skipped-cancel case.
- The integration and routing modules allow a longer service socket name, only for an unused endpoint in a deep folder. The refusals they test are the same.
- The scope module binds real sockets through a short name.
- The native test translates file ownership only where the sandbox shows root as the overflow user. So in the author's run the "owned by root" check on shell, loader and C library was modelled. The report says so.

## Is the report true?

Yes, in what I checked: the eight hashes, 1,559 tests in 46 modules, 38 edits against 14 controls, the counts and folders in the initializer trace, and the native output. One gap: it says an unreadable live process holds, but not that an exiting one does too.

## Acceptance rows

I agree with every row: T4, T5, T6, T10, T11 and T13 partly met; T12 met for the fixture routes. For the connect and client part of T12 I rely on the author's log.

## What I ran

All on the unmodified code.

| Module | Ran | Passed | Skipped | Could not finish (Unix sockets) |
|---|---|---|---|---|
| `test_gateb_b3_glue` | 117 | 109 | 6 | 2 |
| `test_gateb_scope_a2`, one process per test | 31 | 29 | 0 | 2 |
| `test_gateb_integration`, one process per test | 49 | 49 | 0 | 0 |
| `test_gateb_routing` | 69 | 69 | 0 | 0 |
| `test_gateb_b3_capacity` (unchanged; uses `AnchorPace`) | 4 | 0 | 0 | 4 |

No test failed for another reason. A first whole-module run of the scope and integration modules was cut off by my own time limit and is not counted. My scripts and logs are in `scratch/rv/`.

**Not run here because Unix sockets are blocked, and not counted:**
- `test_in_process_connect_checks_listener_then_checks_the_returned_peer`, and the second half of the socket-length test. Both pass with a double that uses TCP and invented peer credentials. That shows order and refusals only.
- the six `WorkloadFixture` tests, including the native one (skipped, because I gave them no relocatable PostgreSQL; they need Unix sockets anyway);
- all four `test_gateb_b3_capacity` tests;
- `test_A10_surviving_postmaster_sidecar_keeps_ordinary_result` and nine cases of `test_A10_T7_adoption_and_readiness_are_separate`.

At most six test processes ran at a time. I could not see other sessions' processes, only the load: 3 at the start, up to 16 later.

## My mutants

24 single edits, each in its own copy with a passing control, run with the socket double.

| Result | Edits |
|---|---|
| Caught (16) | scan skips the postmaster; skips the children; counts any deleted file; ignores a hidden live process; cancel before the check; refusal escapes from the cancel; wrong process checked before a cancel; socket limit 106; socket limit 108; lock limit 107; no length check at creation; no length check for server and client address; no initializer path check; launch checks children only; no scope tag check; socket folder pin unchecked (caught by the full module) |
| Survived, real gap (5) | F-PB1R1-02 |
| Survived, only the native test can catch it (1) | `anchor-data` not created before `anchor-init` |
| Survived, no change in meaning (2) | link count 1 also scanned (already counted once by name); last block count instead of the largest |

## What I did not examine

Real quota, mounts, LUKS, crash or reboot. Native clusters over Unix sockets. The other modules in the author's campaign: counts from logs only. Unchanged code, except where a repair relies on it. PB2 subjects.

## Required answers

- **Material findings:** F-PB1R1-01 and F-PB1R1-02. I launched no agents.
- **Realized results or gate evidence:** yes, I ran and reviewed fixture results. I examined the eight changed files, the named r12 sections, the author's logs and the runs above. The areas I did not examine are listed above. I judged a result material if it could admit something r12 refuses, refuse something it admits, or leave a guard untested.
- **More than one variant:** no candidate was selected. The 24 mutants were chosen before their results; seven that survived or looked weak were rerun against two full modules. The exit race was measured in several setups, each made closer to the product after seeing the last: small tables showed no refusal at first (0 of 100), larger ones mostly did, though one run of 30 had none, and I then added the real helper channel and the missing 0.95 ms. The table shows the last two setups. I tried one repair in two forms, a wrapper and an edit in a copy; both worked.

## SHA-256 of the files reviewed

| File | SHA-256 |
|---|---|
| `src/upms/archive.py` | `42e98e4bf1f647e372918832dde32bc064bda132f81224885661e68b4b606414` |
| `src/upms/gateb_b3_capacity.py` | `16ca88f843d1098a1dbff147c17547cc639830bcc90cfd1e0616ab9d643f07b8` |
| `src/upms/gateb_b3_helper.py` | `823e23334a8be6bb1755865221685db2c8b8387a52f36e73d1ce0ced7567bb9a` |
| `src/upms/gateb_b3_workload.py` | `d071541cae8696b1d56f72a2efe5b65ec5882fefae653ae39355340726e76508` |
| `tests/test_gateb_b3_glue.py` | `246c4a9172bd2b91b985dfb6eec77797b65ef88579d38238d2eb1e098873feea` |
| `tests/test_gateb_integration.py` | `b29deca9f86f34cf40735f90dfa421fac825a523daed9be55102a2e0173971b6` |
| `tests/test_gateb_routing.py` | `a438e0b029ebacca660e0986a9497fb903528746a518ef7802b7145d34485d94` |
| `tests/test_gateb_scope_a2.py` | `40de70984def159f231e2ede9b73f214f821844e2083b4359a4408626dba9ff0` |
