# UPMS increment 16c, piece P19: the worker's answer to a barrier, its one deadline, and the owner's answer inside the restore

25 December 2026. Findings F-B9-01 to F-B9-06. Base: `boost/F29`.
Governing SSDP version: none assigned, so 7.2.1. Author: Claude (Opus 5.6). Nobody has reviewed this yet.

## 1. The first question: may only a process's exit clear the fence?

**Answered before any code was written: no. Ratified sentences stand against it, so it was not built.**

The simpler form: a worker's word never clears a barrier, only the confirmed exit of its process does. Then the counts, the echo, the drop
event and the inventory of each lease could go.

These sentences of Amendment 4 of D4 0.85, point 1, stand against it. They are in force by D-214.

1. For S-7 and ENC-1 (i): "Give the cooperating worker an affected lease and dependent fixture plaintext. Require both to be gone before **its
   acknowledgement clears the worker fence**." A worker that is always ended never acknowledges. This required case could not run.
2. For ENC-1 (i): "With the affected leases held fixed, present two invalid acknowledgements in separate cases." In the simpler form every
   acknowledgement is invalid. The case would pass and show nothing.
3. For D4 §13.2: "`upmsd` authorizes and registers **each lease** as one operation ordered against the barrier commit." One registration per process
   and attempt is not that.

Not against it: "Confirmed exit of the bound process also clears its leases; `upmsd` may end the process." This allows the exit. It does not
make it the only way. ENC-1 (g) also needs to know which process holds which key version. One entry per process would name more keys than
it holds, and the case demands that every listed copy exists.

**What the owner would have to change**, as a proposal, not in force:

- §13.2, in place of the paragraph on the drop acknowledgement: "The fence of a barrier clears for a worker only by the confirmed exit of the
  bound process. At a revocation the worker ends at once, and `upmsd` may end it. A closed connection or a signal sent is not enough."
- §13.2, first paragraph: "`upmsd` registers the attempt, its process identity, epoch and named inputs durably, as one operation ordered
  against the barrier commit, before the attempt's first key can be delivered. It checks each later lease against that registration."
- S-7 and ENC-1 (i): the case of the cooperating worker demands its exit instead of its acknowledgement. The case of the two invalid
  acknowledgements goes. ENC-1 (g) accepts, for a worker, the keys of its attempt's named inputs as possibly held until it exits.

## 2. What was wrong, and what changed

**The worker's acknowledgement (F-B9-01, F-B13-02).** An attempt counted as "nothing held" until its first key was entered in its list. A key
could be in hand before that: in the reply, in the reader's buffer, or in a frame. The worker then acknowledged a barrier too early.

- An attempt now starts as *not dropped*. Only the end of its stage can say that it is, after the leases are seen to be gone.
- The stage also drops the reader's last answer. After an interrupted call it closes the connection, with any answer that nobody read.
- A key is entered only after a look at the revocation, under the same lock.
- The watch over a lease no longer ends in a `finally`. After a revocation it runs on until the frames are cleared. If the time passes first, the
  process ends.

**The process that holds the keys (F-B13-01, -02, -04).** The parent process now holds no key, no session and no model. Each lane has a child
process of its own.

- The end of a child: it writes its reason into a pipe to the parent and exits. That pipe is empty and its own. Nothing else happens between
  the decision and the exit. The parent logs the reason, if the log takes the line at once.
- A new child follows at once after the first end. Each earlier end of that lane within 300 s makes the pause longer, from 0.5 s up to the old
  bound. A completed job no longer resets it, because then an end that comes back again and again would look like a first one.
- `status` shows the ends of each lane as `processing.worker_ends`, with count and last reason.
- *One child for each lane or one for both?* One for each. An end then stops one lane, not both, and it says nothing about the other. The cost:
  one more process of 70 MiB, or of 1.3 GiB while both lanes have the embedding model loaded, and one more serving session. The model loads
  only at a child's first embedding job. I found no memory limit for the worker in D4, and §3.1 allows "`upms-worker` (one or more)".
- *When does a child that holds keys end?* At the end of each stage it shows that nothing is left, or it exits. It does not end after each job,
  because Amendment 4 demands the acknowledgement (section 1) and each new child would load the model again.

**Ends of the worker and the notes (F-B13-03).** The second end over a batch counted against every note in it. Now such a batch is only divided,
first to 16, then to single notes. Only an end over one single note counts against it. A stop that begins while `upmsd` waits for the exit explains
the exit. A lost serving session is no failure of the batch.

**The inventory (F-B9-04).** A missing or damaged entry read as "no lease". Now the row must say its count and its list, and both must fit
together. If not, the worker is listed as a possible holder of any key, gets no further lease, and only its exit clears the fence.

**Ends without need (F-B9-05).** Python's collection does nothing while another thread collects. The stage then found a lease that only a cycle still
held, and ended both lanes. Now it tries for up to 0.5 s. The frames of a handled failure are cleared where it is handled.

**The deadline (F-B9-03).** The time was taken in one place too late and in another too early, and one clearance time stood for a whole scope.

- The time is now taken as the last thing before `COMMIT`. It can only be earlier than the commit, so the deadline can only be earlier. The same
  number stands in memory and in every row that the barrier waits for.
- One wait, in a thread of its own, is charged with everything: connection, locks, statements and the settlement of exited processes. At the
  deadline the caller gets its answer, whatever the thread still waits for.
- What the barrier waits for is a list of rights. For each, the latest possible moment of its end is noted. Only if all are known to have ended in
  time does the first answer say "clear".
- The first answer is written into every right of the list. A restart reads it there, and also the time. A time that cannot be right gives no
  time.

**The owner's answer (F-B9-02).** A caller of the restore could hand in an answer, with any name in it, or the evidence that belongs to an upgrade.

- `restore.decide` now reads the log, verifies the credential against the stored hashes, shows the head, asks, checks the file again, and only then
  says what is proven. `begin` calls it before it writes anything.
- No parameter takes an answer or a source head any more. A decision is bound to its restore's identity, and `stage_loaded` refuses any other.
  The evidence of a source head is made only inside `_stage_archive_at_source`.
- An archive restore over an existing instance verifies against that instance. Its database is started again for this, for a moment.
- A physical restore can verify only against the cut's own credentials, so its private stage is loaded by then. It now decides before the kit's
  new credentials replace those of the cut. The log is published into the stage only after the decision.

**The physical tests (F-B9-06).** Each of the five has a pair of clusters of its own. The one for "yes" lacked the replica's log, so the replay waited
for ever. It now names that log, demands an instance that serves, and checks the staged proof and the final record apart.

## 3. What is now checked

New or changed cases, each failing without its repair (section 6):

- `test_worker_leases_db`: the first key in hand; a count that cannot be the worker's own; the other lane's collection; a handled failure; an unread
  answer; damaged rows; **a real crash of PostgreSQL between two registrations**; a slow commit; **overlapping barriers**; a restart after the
  answer; an impossible time; a hanging connection, table and commit lock; two lanes with ends of their own; a log that takes nothing.
- `test_long_text_index_db`: `SharedEnds`, `ExplainedEnds`, and the watch after a revocation in both paths of Tier A.
- `test_increment16c8e_db`: seven substitutions at the public restore, each refused with nothing loaded and nobody asked; a decision of another
  restore; a log that changed between the question and its use.

Three tests were changed for another reason. `Neighbours…ends_its_worker…` had a race of its own: a single bad note now waits 1 s after its first
end, and could come due between the test's look and its build. I saw it fail in 3 of 10 runs here and in none of 7 on the base. The test
now sets the note aside after it has checked that the note waits. 6 of 6 runs then passed. `test_increment16c8f_db` no longer wants the reason on the
error output of `--once`, only exit 125. The fixtures of the restore tests now have a real owner with a real credential.

## 4. Measurements

All on the shared host at a load of 14 to 19, once or three times each. They are orders of size, not qualification.

| What | Result |
| --- | --- |
| Standstill of the lane after a deletion ended its process | new process after 15 to 16 ms, first request for work after 71 to 76 ms (3 runs) |
| The other lane during that time | goes on; its longest silence was 0.57 to 0.59 s, with an idle pause of 0.5 s between its requests |
| Loading the embedding model, once in the new process, at its first embedding job | 2.28 s, 3.09 s of processor time |
| A worker process without the model, and with it | 70 MiB and 1,327 MiB resident; 47 and 1,283 MiB proportional |
| E1 build of 1,000 short notes, 1,004 leases, here | 14.5 s, of it 8.8 s for registrations; median 8.0 ms, 95 % under 14.7 ms |
| The same on the base F29 | 15.3 s, of it 9.5 s; median 8.7 ms, 95 % under 15.4 ms |

So a deletion that ends a worker costs a lane about 0.1 s, and about 2.4 s if its next job embeds. Without a deletion during a job there is no
standstill. **The registration of leases takes about 60 % of such a build.** This is the cost named in Q5. It has not changed: the
difference to the base is noise. Several leases in one registration would lower it. The texts allow this only if the whole batch is one
operation ordered against the barrier. I did not build it, because it was not asked for and touches the daemon's request that P21 holds.

The simpler form of section 1 would lower it only if one registration for each attempt were allowed.

**Product lines:** 593 came and 362 went, so 231 more. The largest shares: `release.py` +184/−103, `worker.py` +125/−82, `restore.py` +108/−39.
`restore_command.py` and `physical_restore.py` together lost 24. The simpler form would have shrunk the code; the present form could not.

## 5. Runs

At most two processes at once, over TCP, without Unix sockets. Logs: `.dev/logs/boost/P19`.

| Modules | Result |
| --- | --- |
| `test_worker_leases_db` 45, `test_release` 13, `test_credentials` 11, `test_restore` 49, `test_index_e2` 23, `test_index_rebuild_db` 84, `test_deletion` 46, `test_lifecycle` 24, `test_committer` 23 | pass |
| `test_increment16c_db` 24, `16c5` 23, `16c8b` 91, `16c8c` 36, `16c8d` 28, `16c8e` 20, `test_search_waiting_db` 70 | pass, some skipped for sockets |
| `test_gateb_routing` 69, `test_gateb_integration` 53, `test_upgrade_serving` 10, `test_restore_assembly` 51, `test_replica` 71 | pass; in the last two 31 and 36 were skipped for sockets |
| `test_long_text_index_db`, `test_index`, `test_increment16c8f_db` | one error each in the first run; see below |
| `test_contained_restore_db` | 1 failure: `test_TE_02_every_mark_survives…`, 58 ≠ 53. **The base fails too** (64 ≠ 59). Not touched |
| `test_increment16c8a_db`, `test_increment16c6c_db` | 1 and 2 errors: the sandbox refuses Unix sockets (`RetiredNamesMirror`, `RoundTwoMirror`) |

The three errors of the first run were mine. The log helper let a `TypeError` through when the error output is no file; it now lets nothing
through. One new test left an open attempt for the next. `EnvelopeArchive` deletes the source's keys before the restore, and the owner's check
now needs the server key; its fixture reads that key and the credential before. After these repairs
`test_long_text_index_db`, `test_index`, `EnvelopeArchive`, `SurvivingLogAnswer`, `DropSignal`, `LastingWorker` and `Restarts` ran again, and so did
`test_restore`, `test_credentials` and `test_upgrade_serving`. All pass. In one of these runs the SIGINT case of `Restarts` failed, because I had started that run in the
background of a shell, which ignores SIGINT. In the foreground it passed 3 of 3 times, and with SIGINT ignored it failed again.

**Not run here, to be run outside with Unix sockets:** all of `test_increment16c8f_db`; in `test_restore_assembly` the five `PhysicalCut…` classes,
`PhysicalCorruptionCut` and the archive and replica commands; `test_increment16c8e_db.CopiedLogCommand`; the classes of `test_increment16c6c_db` that
use `restore_copy`; `RealWorker`; `StoppedDaemon` and `QueueProcesses` in `test_increment16c8c_db`; `test_allocation_growth_db.ServedGrowth`;
`test_migration_contract`. **The command path of point 3 and the repaired "yes" test of point 4 have therefore not been seen to pass.** That covers the
restart of the replaced database for the owner's check, and the new order in the physical restore.

## 6. Mutants

25 new ones with the prefix `p19_`; each fails its named test. 26 older ones had lost their place. All 26 were set to the new code; none was
removed, because each rule still exists. 25 of them were run again and fail their tests. `t1_x25_sweep_before_the_queue` needs Unix sockets and was not
run. In a first round three new ones survived. For two the named test was the wrong one. For the third the test was too weak: the second lane never ended.
It now ends once, and the mutant fails. The physical path has no new mutant, since nothing here could run it. All 2,681 anchors are valid.

## 7. What stays open, and weak points

1. **F-B13-05** (the serving generation across restarts) is not part of this piece.
2. **The cost of each lease** is unchanged (section 4).
3. If the process of `upmsd` ends between the last clearance and the first answer, nobody knows afterwards when the clearance came. The first
   answer after the restart is then a failure, though it may have been in time. A retry succeeds.
4. The background purge looks at a fence with no time to wait. That look counts as the barrier's first answer.
5. A reply with a key is in hand for a moment before the watch over its lease begins. A lane that hangs right there is found only by a
   barrier, not by the lease's own time.
6. An exit that `upmsd` sees later than 0.5 s after the connection closed is attributed to no batch.
7. `Guard` still prints before its exit when the serving session is lost. A blocked log could hold it. That code belongs to P21.
8. `upms-worker --once` has no parent, so an end over a lease shows only as exit 125.
9. `processing.worker_ends` is a new field in `status` that D4 does not name. Proposed for D4 §15, not in force: "`status` shows for each
   worker lane how often its process ended itself over its leases within the last 300 s, and the last reason."
10. A program that runs in the same process can always reach Python's private names. The restore now offers no way in; it is no protection against
    code that wants to forge a decision.
11. The archive command reads the log once to find the copies it must ask, and the restore reads it again. The daemon is stopped at that time.
12. Edits near other pieces: in `daemon.py` only `op_index_schedule`, `op_index_revoked` and `closed`; in `committer.py` nothing in `insert_all`; in
    `worker.py` `Guard` and its checks are as they were.

No serious challenge. The ratified texts can be met; section 1 only says which of them stand against a simpler form.

## 8. The four questions

- **Material findings.** F-B9-01 to -06 and F-B13-01 to -04 were real, and are repaired in the code. For the physical "yes" test and the restore
  commands this is unproven until the outside run. New: the registration of leases takes about 60 % of an index build of short notes. And
  `test_TE_02…` fails on the base. I launched no agents.
- **Realized results.** Only test runs, mutants and the measurements of section 4, on made-up data. Examined: the worker's leases, the barrier's
  deadline, the lost batches, the restore's owner check. Not examined: anything over Unix sockets, two real workers with the model under load,
  a full index of real size, a crash of the host, the full suite.
- **Variants.** At least five designs or changes after a result: the wait for a child by process handle (this Python lacks it) and then by pipe;
  the lost-session test in three forms; the bad note's wait in the test; the log helper. For the choice of one or two child processes I
  measured the cost of a process and did not build the other form. Selection was by the texts and the tests, on the same made-up data; there is no
  held-out data. This is a lower bound, because the early part of the work is known to me only from a summary.
- **D1 and D2.** No judgment here rests on D1 or D2 authority. I did not search for tensions against them. D-214 for Amendment 4 was used.

## 9. Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `8254b2abf5718f4707ac4137bd469caf7f828344c2c65d62fd7fb0017fa0277b` |
| `src/upms/client.py` | `db66dd8622e4e06f684c42bf9d5130950aabec430afa3cd6cf39f4cba22413f0` |
| `src/upms/committer.py` | `1c8e6adc4a900415275bf4ab7349a63b99fd38a3b393e65612334ea9172d425e` |
| `src/upms/daemon.py` | `baf1f2f7c2f5c9bcbd46ebbf08616e0e3c149096ffde868049e81ac4c1e05bc6` |
| `src/upms/index_jobs.py` | `71f2342b56e5251ce30fe1ee944c1e863e11aa745167e249bdc29325af743b92` |
| `src/upms/physical_restore.py` | `2676d7be65ded716c7af500adf8371a110793cc3da3da8a27598493ef09bab90` |
| `src/upms/release.py` | `11de2d89555e10c1f6a74ea58293fe8fe888c0ccde5dbd5ab84180811d2d0643` |
| `src/upms/resources.py` | `0f2e60ff1fd958144be58e483721e9ab5e34684d12e3eee3b552ae04b7772ed3` |
| `src/upms/restore.py` | `1e784b086ff014580ff5bdc79f692f3bbc85464f81b9a1ddb91f2ad70480c8e4` |
| `src/upms/restore_command.py` | `8b78647b1ccadef62803dbe856029a154b18e5ddf9eb8badf284eb8b70484344` |
| `src/upms/worker.py` | `39e223945440db413d8fce056ad6efb53932b81db55a228173b6edc8d7cdad56` |
| `tests/README.md` | `b4626e34cea3a8e6da46307af171f84780b514a562c050149351cf185e808667` |
| `tests/review_mutants.py` | `eeced77d05918bfcdb1059121103c6d8920df080a5318580dce563f6962b3cea` |
| `tests/test_contained_restore_db.py` | `3844af3057febb431ece2cc8efc8df6619607ead01a65e9bf61b770c7f8e9449` |
| `tests/test_credentials.py` | `664ae1198c790bb600ed8ef6a6912f8d07761ff8ef6f5f24bda9684b8c1adb24` |
| `tests/test_increment16c5_db.py` | `fe814fa6d9fc19fe005f0628dd198a112c281e7291895a0d7475175899c4b1c8` |
| `tests/test_increment16c6c_db.py` | `0e31124387afd6451b51edcd6f84629899a31d85c7c1e1dc9b53a97c09d8ef21` |
| `tests/test_increment16c8e_db.py` | `bc9b1e152469459785f32b63402e20af388b4ef5c36bf1d60bf78b50dd92e6a3` |
| `tests/test_increment16c8f_db.py` | `5c8543e5e410cd67055497d2ced087b4a23d1c0a6b7ce831ee3ba898708014a9` |
| `tests/test_long_text_index_db.py` | `747c416c175aaaa7ab7fd61ed5bd2874cd4a7c54afb470f72702d0a87a222f4f` |
| `tests/test_restore.py` | `5878947c0b8c0845b2ac23d4a2bc7b01cb14edc3b44d235dd49980dc99abd1e7` |
| `tests/test_restore_assembly.py` | `c93f20daff4e3ef8a45e6a0fc5f0ae13899c61068e41687115a5237df51c31de` |
| `tests/test_upgrade_serving.py` | `0b283a1d780f7d6228e1e3f1c0264c61ccd92cd8ab72072dc402a8ef06a85a03` |
| `tests/test_worker_leases_db.py` | `de42dd7e821510df0d94eb43d44ea9ec590ceb930f7192efea01d5ee3183d644` |

Measuring and helper scripts, not part of the product: `scratch/p19_*.py`.
