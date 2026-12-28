# P42 · lost, unreadable or key gone (F-B33-05 to -09) · 25 December 2026

SSDP 7.2.1, D4. Author: Claude (Opus 5.6). Not reviewed yet. In force: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13. Sources: the brief P42 and the Sol review of P37R3. No contract and no schema changed.

**Four repairs are in place. One part is not done: publication, mirror repair and startup recovery still read files under the commit or operations lock.** The section "Not done" gives the choices and prices. Every module that I ran passes on the new code, except 27 tests that also fail on the unchanged tree (see Checks). Tests that need a Unix socket were skipped here.

## What was wrong, and what changed

### F-B33-05 · one distinction in every phase

The same disk error had three meanings. In some steps of a publication it escaped as a raw system error. In a reissue it could read as "replacement lost". A key that no longer exists was tried again without end.

- **Publication** (`capture.py`). Any system error in any step now gives `payload_unavailable{payload_io}`. A start goes on and lists the text. If old stages cannot be listed, the staging task tries again.
- **Reissue** (`restore.py`). Both handlers pass `payload_io` on. The scope stays closed and nothing is written to the log.
- **Deferred language** (`deferred_language.py`). A key that the KMS no longer has, or that does not open, stops the note. A KMS that is away, or a lease that ended, only makes it wait.
- **Fresh name** (`objectstore.py`). A second copy in the same second now gets its own name. Before, it failed at the name of the unreadable first one. This serves the mirror, the local store and the owner's repair.
- **Owner's repair** (`objectstore.py`). It may now replace a committed file that cannot be read, with verified bytes. Any other publication leaves such a file alone.

Against Amendment 13, Text S: `payload_io` and `kms` are not in the list of terminal results, so none of these refusals is stored. The code did this already.

### F-B33-06 · work without a disk read

- **Full read slots** (`deferred_language.py`). The exclusion of a restricted note needs no text. It is now recorded while eight reads hang. Other notes wait without being charged with a failure.
- **Status** (`daemon.py`). The repair list no longer reads a payload. A text leaves the list with its repair, or when the staging task can read it again (every five minutes). **Price:** a text that is back can stay on the list for up to five minutes.

### F-B33-07 · a vector that came too late

An offer was compared first and committed later. A vector published in between was missed, and no criterion was named. The offer now remembers which vectors it compared, for the candidates and for the named key. If another one is there at the commit, the offer is prepared again, at most five times. Then the request is refused with `processing_deferred{comparison_changed}` and nothing is stored. The same request can be sent again.

I chose "prepare again" over "name the criterion as not evaluated". Readings I-199 and F-I10B6-A01 forbid that a candidate decides a stored reason.

### F-B33-08 · the cause for the owner

A fixed list holds three causes: `kms` (key store away), `key` (it answered that there is none), `io_error` (disk fault). They now appear at:

- the load of a stopped instance, and the owner's verification there and before a surviving log;
- a start without its log key; a physical cut without its secret (this said `kms` before);
- a physical restore that asks nobody about the surviving log: one line on standard error, `upms: live_owner_not_asked`;
- the restore checks and the image and source checks.

A missing file has no cause, because it is not a disk fault. The credential gate itself is unchanged: a client still gets `unauthenticated` and nothing more.

**One point of the finding I did not repeat.** Raw startup errors do not reach the owner as a traceback when `upmsd` runs as a program. It already prints `startup_error` with the kind and the place. I left that code.

### F-B33-09 · the missing tests

- Same second: the mirror test and the contained-repair test now use a fixed clock.
- A really missing file: the test of a lost text removes the file and also checks that the text itself reads as unavailable.
- Entry into saturation: eight reads really begin and hang, one after the other.
- Image: the capture and the verify load have injected faults of all three causes, and one without a cause. This test uses stand-ins around the real functions. It is not a round trip.

The backup and wrong-key tests are Codex's (P41).

## Not done

**1. Blocking file work under shared locks.** `ensure_published`, `publish_live`, `recover_publishes`, the mirror repair and the owner's repair hold the commit or operations lock while they read and write files. A disk that hangs there still blocks all changes.

| Choice | Gain | Price |
| --- | --- | --- |
| A. Publish outside the lock, look for a deletion afterwards and remove the file again | A hang blocks nothing else | A deleted text's file can exist for a moment. A crash in that moment leaves it. This touches the deletion guarantee, so D3 and D4 must decide. My estimate is more than 80 lines |
| B. Verify and copy outside the lock; only the final rename and a second look at the deletion stay inside | The long reads leave the lock. The deletion guarantee stays | The rename and its sync can still hang. The verified copy must be bound to the rename. My estimate is 80 to 120 lines in four files |
| C. Keep the lock and give each read a time limit in its own thread | Small | A write that was given up may still finish later, outside the lock. That is worse than waiting |
| D. Leave it and say so in the text | None | The finding stays open |

I recommend **B**, as its own piece.

**2. `status` with a mirror.** It still asks for the state of the mirror, and that reads the mirror's files. The simplest repair is to report the last result of the one-second mirror task. Price: `synchronized` can be out of date by one round, or by the length of a hang.

## Weak points

- A disk that hangs in the staging task's look at the repair list stops that task, and so the expiry of old stages. It holds no lock.
- A vector that arrives after the commit and before a repeat of the same request still hides the limitation (question 1).
- A stage that cannot be read stays on the disk if its text is committed. This was so before.
- The disk faults are a list of six error numbers. Another number gives no cause.

## Questions for the text

1. **D4 §12.1.** An offer lacked a vector at its commit. The vector arrives later, and the same request is repeated. Today the repeat no longer names the criterion, and an existing test demands this. Should the first limitation be kept? The price is a stored list of the candidates concerned.
2. **D4 §18.** Is `comparison_changed` a good name for a reason of `processing_deferred`?
3. **D4 §21.** May the repair list be up to five minutes old?

## Checks

**New and changed tests on the old code.** All fail, with one exception: the test of a lost text also passes there. That change only makes the test stricter. The status test fails on the old code because a function is missing; its mutant shows the read itself.

**On the new code** (exit 0, except where noted):

| Module | Result |
| --- | --- |
| `test_large_capture_db`, `test_increment16c8b_db`, `test_increment10b_db` | pass, whole modules on the final code |
| `test_session_capture`, whole, on the final code | 1 of 47 fails: `test_checkpoint_expand_continues_the_projected_document`. This is the unstable test of F-P37R-02. Repeated alone it failed 1 of 3 times here and 2 of 3 times on the unchanged tree |
| `test_increment16c5_db`, `test_increment16c8e_db`, `test_upgrade_source`, `test_objectstore`, `test_restore_assembly` | old modules pass on the new code; the new and changed tests in them pass in their own run |
| `test_coordination`, `test_credentials`, `test_daemon`, `test_increment10b`, `test_increment16c5_round1`, `test_increment16c6b_db`, `test_language_worker`, `test_replica`, `test_restore` | pass |
| `test_gateb_routing` | 1 of 69 fails: `test_W12_E05_E07_E20_enrolled_serving_reuses_startup_acquisitions` |
| `test_upgrade_image` | 25 of 46 stop, most of them because a test server does not start |

The unchanged tree gives the same routing failure and the same 25 image errors. I think the cause is the missing Unix sockets, but I did not prove it. **So the real image round trip is not shown with my change.**

**Mutants.** 26 new ones (`p42_`): each fails at an intended check or at the injected error. The anchor check finds no fault in 3,094 definitions. 12 older ones had lost their place and have it again. Ten of them fail as they should. One needs a Unix socket and was skipped (`c16c6c_r2_x26_no_startup_payload_repair_listing`). One survives (F-P42-01).

**To run outside the sandbox:**

- `test_upgrade_image` and `test_gateb_routing`, whole;
- `test_replica`, `test_restore_assembly`, `test_increment16c5_db`, `test_increment16c5_round1`, `test_increment16c8e_db` and `test_increment16c6c_db`, for their skipped tests;
- the mutant `c16c6c_r2_x26_no_startup_payload_repair_listing`.

**A mistake of mine in the runs.** The waits between my runs did not work, because a command in the sandbox cannot see the processes of another. For some minutes up to about eight test processes ran instead of three. I stopped the extra ones. One further batch, the new tests on the old code, was set up wrongly and gave no result; I repeated it on a separate copy.

## Findings

- **F-P42-01 (test, small, older than this piece).** The mutant `p20_failure_keeps_its_frames` survives, on the unchanged tree too. In an earlier run (P25) it failed. The probe leaves out frames of the test files. The product no longer keeps the key or the text in the frames that this mutant holds, so the mutant probably shows nothing now. I left it as it is.
- **F-P42-02 (test, small, repaired).** The mutant `c16c8b_r3_f1_man_no_tagged_only_attempt` failed only with a type error, not at a check. It now leaves out the excluded notes and fails at the check.
- **F-P42-03 (product, material, open).** File work under shared locks, part 2 of F-B33-06. See "Not done".

## Merging

I tried the merge with the trees of P41, P43 and P44 as they were at 21:16. The product files merge without conflict. `review_mutants.py` conflicts at its end with P41 and P44: keep both blocks. `test_increment16c6b_db.py` conflicts with P43 in the test of a lost text: keep P43's counter and its checks, keep my removal of the real file, and do not raise the stand-in error for "lost".

## Tensions with D1 and D2

I looked in the P37R3 review, in readings I-188 and I-199 and in the findings F-I10B5-A01 to F-I10B7-A01 for recorded tensions about availability and coverage. F-B33-07 bears on D1 F-46 and F-49, as the review says. I found no other. I did not read D1 and D2 anew, and private discussions and other branches were out of reach.

**Realized results:** none produced, none reviewed. No quality or performance number was measured, so there is no null envelope. **Variants:** one per repair. None was selected by a result.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/capture.py` | `54aa2d6c2ebef0521b7436b8c9e9e5197712fd550d02481a31880bcb2efa6289` |
| `src/upms/coordination.py` | `97e2f905238c4b2cad518e124f8bf348b13b382947377670f5e5bb1ed707cc36` |
| `src/upms/crypto.py` | `f9adafb7cd0ec66f9b1f167c8e8a589975e5186f72efbf484dceb97d35acc521` |
| `src/upms/daemon.py` | `2bd2a05baa80c61002c3871479c22c8256ee960728a0a26894a3d402ae58bb29` |
| `src/upms/deferred_language.py` | `d62a11c03b2efea6d9f1f31d1f481abbf24642a0a4007312ffdbf3525a2b3515` |
| `src/upms/errors.py` | `b9552f00526ee09d09517d5b6d4e36ebe737cf2914e2cf08560a0b18b76f1471` |
| `src/upms/label_index.py` | `74f38a8c4af2af835024be0101aa9ac337fb57a5d3b43736efdeddb6e5ee498a` |
| `src/upms/objectstore.py` | `6b606f6a17d9b347e8937744dcf7f869f3a00928d0629ada10136bb18785466a` |
| `src/upms/physical_restore.py` | `671af4370463dde8fdff7f323d3f3d292338a0ba1384ffb951ae1c432dad402a` |
| `src/upms/README.md` | `63dfcdbad3737b53c4a9e5565e1fd80151e3693216fe25ab50cc4dfc4d8752fe` |
| `src/upms/restore_command.py` | `04a024d8db3f6941700a35d3a644d9906e214a348ae177cac3ab9bdbb620d61e` |
| `src/upms/restore.py` | `e240b110f787263cb14a3399fbdd8d397646a9561110ef5afbe2886e5f86f4c3` |
| `tests/review_mutants.py` | `158749ee260fb87f433ccd74948fbf65386ddbd018850efc941d4709bfc18280` |
| `tests/test_increment10b_db.py` | `3d8e79d4722ece4bd963ef2c3d5acf9c0b505ad80a37e7e39c47f0cd2e59916c` |
| `tests/test_increment16c5_db.py` | `194aa0c9185a93fd072d6ff85eb70d3e126dbab38dfc06ca2f952359c59e6671` |
| `tests/test_increment16c5_round1.py` | `b91e2036577d5d9f8c7d46556fb670db47e688124764129e8ff9598913ff168f` |
| `tests/test_increment16c6b_db.py` | `04f4fb69ed7f67563806feebae8b8ff4d0f3b5fb93d3ac19b20a8db9e1febf58` |
| `tests/test_increment16c8e_db.py` | `ae3638dc05c24e3bd44b859cfa2f6ee32a9037536ef85d0ad7f6435a6d28293d` |
| `tests/test_large_capture_db.py` | `ed89d55de4eabefcc77de88f80e2bf469e8b9dd214dbcbcfc9c81bfda33a9e8b` |
| `tests/test_objectstore.py` | `a140b04773c486c43f2ce008cf3b17ea66ef050cedb774dd7adf21df52c432f2` |
| `tests/test_replica.py` | `85cb73c65baf0eaca55abbeb506fac5e0230903d6ee2ba2ddd5acbe1d4517a6b` |
| `tests/test_restore_assembly.py` | `bd694f709857d24b1f45203ed730a804a2aff66f23b845d2e46b8c8f9f807264` |
| `tests/test_session_capture.py` | `48e63bd55b2352f7353e7bcda8c5f014f318c7cc4b013ecd719272a12c7ce271` |
| `tests/test_upgrade_image.py` | `0318e065806cf617d9cb4d61877a0285c9101f9ffbb746c5a689dd32816409b9` |
| `tests/test_upgrade_source.py` | `104034b8aef1d4490bbb9adffbc4406fb4b331b8873a11b78b7a4bb00a0b421d` |
