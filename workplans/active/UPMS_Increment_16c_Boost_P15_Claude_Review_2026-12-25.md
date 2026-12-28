# P15 · Review by Claude · 25 December 2026

SSDP 7.2.1 · D4 implementation review. Author of the code: Codex. Reviewer: Claude (other model family). Read against D4 0.85 and evidence 1.89 with Amendments 1 to 6 and 8, on the tree with twelve merged pieces.

## Verdict: NO-PASS, narrow

The repairs for captures, for the identifier's deadline and for the recorded version work. A barrier can still wait longer than 2 s behind the span rows of a redaction (F-RP15-01). The deferred path now makes progress, but it is slow and commits one barrier per span (F-RP15-02).

## Findings by weight

**F-RP15-01 · medium to high · `src/upms/lifecycle.py`, `_copy_spans`: a redaction of a large text holds the commit lock while it writes its spans one row at a time.**
- *What goes wrong.* The owner removes three bytes from a text of 969 KB with 17,000 spans. Everyone else's correction, restriction or deletion waits until it is done. The redaction itself also misses the 2 s of §13.2. The result is late, not wrong.
- *How I know.* Measured on the merged tree, at a load of about 22:

| | Copy of the spans | Whole redaction | Correction that arrives 0.6 s later |
| --- | ---: | ---: | ---: |
| As it is | 4.06 s | 4.58 s | 4.02 s |
| Same rows in 1,024-row COPY statements | 1.58 s | 2.17 s | 1.61 s |

- In proportion, 182,909 spans (the report's 10 MiB sample) would need more than 40 s. This is a projection.
- *Relation to P15.* The code is older. It is a second way to F-B6-03: a barrier behind span rows under the commit lock. The report does not name it.
- *Shortest repair.* Collect the rows and copy them in groups. **Do not simply call `insert_all("span", rows)`.** The redaction is itself a registered barrier, so `barrier_pending()` is true and `YieldCapture` is raised with nobody to catch it. I tried this, and it fails in that way. Let the capture ask for yielding with an argument, instead of deciding by table name and row count. Even then the largest texts miss 2 s. That part belongs to the owner question below.

**F-RP15-02 · medium · `src/upms/deferred_language.py`: one manifest, one lease and one barrier for each span.**
- *What goes wrong.* A note with several hundred marked parts, captured while its scope was contained, needs minutes after the review. Measured, with the 0.5 s pause between two turns added:

| Note | One turn (median) | With the pause | 300 spans |
| --- | ---: | ---: | ---: |
| 1 KB, 40 spans | 0.37 s | 0.87 s | about 4.5 min |
| 936 KB, 40 spans | 0.49 s | 0.99 s | about 5 min |

- The last column is a projection. The lane handles one note at a time, so other notes wait too.
- *Two more effects.* (a) Each turn ends in `release.fence`: 40 spans raised the scope's barrier epoch 40 times. Before P15 it was once for each note. Each barrier fences the answers that are prepared but not yet sent in this scope (`release_revoked`), and revokes a sweep job's leases there. For 300 spans this happens about once a second for minutes. (b) Each turn needs the ordinary lane to be free. After a restore the index worker uses that lane most of the time, so 300 free moments are needed instead of one. Both effects are by reading, except the count of barriers.
- F-B6-02 asked for several spans in one lease-bounded step. P15 chose the smallest step.
- *Shortest repair.* Select a bounded number of spans for one manifest and identify them until a fixed part of the lease is used. Publish the finished ones in one commit and leave the others due. A failure still loses at most one step.

**F-RP15-03 · low · `src/upms/daemon.py`, `handle`: which requests count as barriers.**
- *Too few.* A withdrawal of rights (`set_permissions`, `set_scope_config`, `set_session_grant`) and the start of a scheduled bulk deletion also advance the barrier epoch, but do not register. They wait for the whole commit of a large capture, as a correction did before P15 (13.79 s in the report). §13.2 names only deletion, correction and redaction, so for the withdrawals this is a gap and not a breach.
- *Too many.* A request counts before its rights and arguments are checked. An agent that repeats a refused `correct` makes a large capture roll back each time.
- *Shortest repair.* Register in `logged.run` and in the purge controller, after the preparation has succeeded. Otherwise add the missing operations to the list and state the remainder.

**F-RP15-04 · low · `test_p15_barrier_from_arrival` detects its fault only by a small margin.**
- With the fault `p15_barrier` the correction took 2.27 s against the limit of 2 s, at 1 MiB on a loaded host. On a faster or idle host the fault passes. *Shortest repair:* also assert that the capture yielded, which is that the span insert was entered more than once.

**F-RP15-05 · low · A third large capture is now refused at once** with `payload_unavailable{worker_saturated}`. Before, it waited for up to ten minutes. This is right for a manifest that must not start. But `upms add` does not try again, and neither README file mentions it. *Shortest repair:* say in the README that the same request can be sent again.

## Answers

**1. Are the named findings repaired at the cause?**

| Finding | Reading |
| --- | --- |
| F-B6-01 deadline | Yes. One absolute deadline runs from unwrap to decoding. The child sets its own kernel timer before it receives text |
| F-B6-02 endless retry | Yes for progress. Cost and barriers: F-RP15-02 |
| F-B6-03 waiting barrier | Yes for captures. Open for redactions (F-RP15-01) and unregistered barriers (F-RP15-03) |
| F-B6-04 version of the rule | Yes. The rule is in the recorded version, and an old approval no longer counts |
| F-B6-05 error of a retry | Yes. Nothing is recorded before a turn is reserved, and a known failure is recorded |
| F-B6-06 missing tests | Yes, apart from F-RP15-04 |

**2. The two mechanisms together.** After the renaming they share no state. `_barriers` (P6) holds the epochs that an open transaction will commit. `_barriers_waiting` counts requests. No other use of the old name was missed. A yielding capture first rolls back and gives up the commit lock, then waits. It holds no lock that a barrier needs, so I see no deadlock. The rollback also passes through the replica's transaction as an ordinary error, before its commit.

**3. A barrier request that never ends or fails.**
- *Fails:* the count is lowered in `finally`, so the capture continues. By reading.
- *Never ends:* `wait_for_barriers` has no limit of its own. The capture then waits as long as the barrier does, and ordinary indexing and deferred identification stay off for all scopes meanwhile. I found no step in these requests without a limit, but I did not search all of them. A limit with the retryable refusal that already exists would remove the dependence.

**4. Does it weaken something that held before?** The rate of barriers in F-RP15-02. I found no weaker right, deletion or log. The old bounds in the changed tests remain.

**5. Would the new tests fail on their fault?** The five planted faults that I ran fail at the intended assertion: `p15_barrier` (small margin), `p15_progress`, `p15_saturation`, `p15_admission`, `p15_parent_clock`. `assertLess(elapsed, 2)` can fail on a correct product under heavy load. The largest value here was 0.46 s.

**6. Smallest clear change?** Yes, except that `insert_all` decides about yielding by table name (F-RP15-01).

## The SERIOUS CHALLENGE (F-B6-03, D3/D4)

- *My reading: justified as a gap, not a contradiction.* §16 puts barriers before captures, and §13.2 sets a target of 2 s. No text says how many barriers may arrive, or by when a capture must be finished. A capture that cannot commit between two barriers therefore starves, in agreement with the texts.
- *How likely.* It needs about one barrier each second for as long as the commit takes. The report's largest passing sample is 608 KiB at that rate. One person does not do this by hand. An agent or a script that corrects many notes can. A starved capture also holds back indexing, so the harm is wider than one text.
- *It need not block this piece.* No data is lost, and the client has no false receipt.
- *For the owner.* I suggest a limit on the number of spans in one commit, or a limited number of yields followed by a retryable refusal. Invisible staging of spans is the larger change. The decision should include redactions, because F-RP15-01 has the same cause and a redaction cannot yield.
- *The proposed sentence* for §§6.2, 16 and 18 fits the code. It should also say that a barrier can roll a capture back, and that a capture has no promised completion time.

## What I ran

- Passed: the P15 tests in `test_large_capture_db` (5, at 1 MiB) and `test_language_worker` (5).
- Five planted faults. Probes for deferred notes (40 spans; for the large note 12 turns) and for redaction (as it is, grouped, and grouped with yielding). Synthetic texts, shared host, one to three runs each.

## Not checked

- The 10 MiB samples of the report, and the runs of whole modules.
- `p15_encoding`, `p15_spawn`, `p15_decode` and `p15_approval`.
- A live replica, a restore from an archive, and processes over Unix sockets. My sandbox has no such sockets.
- A real index worker beside the deferred lane.
- `committer.py`, `daemon.py` and `review_mutants.py` differ from the hashes in the report because of the merge. I reviewed the merged files.

## SHA-256

```text
53536466be07148ee841b35b4ddd613b82afa71f095c139e46b3108e41d144b1  P15.diff
6674fd26173b4c4afb8833c6bc73acdf383f338c8e5ca2ced744adb6229a1817  workplans/active/UPMS_Increment_16c_Boost_P15_Report_2026-12-25.md
dd01b27b4f62521304856f668f63c55d2deac5e0c1159cc29d2ad7a9ec78d013  src/upms/capture.py
7456c8f47d37cadc5a610d884b026f2207c90d06adef0c6ebd7bf6cf1717ca8f  src/upms/committer.py
000e82824f9a5715b4d111f733a838224dfd18eff71f08bfc0fd5bb08e70e7ae  src/upms/daemon.py
00a63b55419a90df9fad24a2b20202c59a34688605692be917d70602268ca85b  src/upms/deferred_language.py
c74d9d8d2d69cf617d15345e1ddcfe1ae749495a786f37ace5bee839fd23c1db  src/upms/lang.py
60031c5843b420a6c4fc19340b2a5ac79f2f47b5f4982245d8b9993f09050557  src/upms/language_worker.py
e94fe14753d4e3ee8ac13ed07bdad9dc05aa04e52396b698fc048020c3d7a082  tests/review_mutants.py
2e592dbbcc6380843da3c0c4b145e4515dbe2576096fc3ce4371c946429ad2f3  tests/test_increment16c6b_db.py
811a63a0e1ffc1297492282e7ddb127c97f8d94bb064cf4e578114bd475807f2  tests/test_language_worker.py
62bfb8cbb7b83862fdeef9e9573fe9cb43c361209e54526d6cde538780e042fb  tests/test_large_capture_db.py
```
