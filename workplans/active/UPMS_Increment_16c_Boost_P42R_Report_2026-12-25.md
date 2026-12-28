# P42R · files outside the locks, and a purged text that came back · 25 December 2026

SSDP 7.2.1, D4. Author: Claude (Opus 5.6). Not reviewed yet. In force: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13. Base: `boost/F63`. Sources: the coordinator's task P42R, the Gemini review of P42 (F-GP42-01 to -05), and Codex's unfinished probe `b36_witness.py`. No contract and no schema changed.

**The suspected fault is real: on F63 a slow read put a deleted text's file back after its purge, when its key was already destroyed.** It is closed on every path that publishes or copies a committed text. The same mechanism takes reading, hashing and writing of these files out of the commit lock and the operations' lock.

**Runs.** 23 modules, at most two at a time. 21 pass on the final code. Two do not, for reasons outside this piece:

- `test_increment16c6c_db`: two errors, because the sandbox allows no Unix socket.
- `test_session_capture`: one failure in `test_checkpoint_expand_continues_the_projected_document`, the known unstable case F-P37R-02. The module had passed once before on this tree, and this case passed alone afterwards.

Two more names in my list (`test_archive`, `test_physical_restore`) do not exist, so those logs show only an import error.

## F-P42R-01 · a purged text came back (must, repaired)

**The case.** A committed text has only its staged file. A read finds no committed file and publishes the staged one, without a lock. It stops after it has read the bytes and before the new file has a name. The deletion is confirmed and purged. Then the read goes on.

**On F63** (`logs/boost/P42R/read-F63.log`):

- One file stayed in the objects directory, under the text's own name. No later step removes it.
- The key was `destroyed` at that time. The file is ciphertext that this instance cannot open any more.
- The client got `release_revoked`, so the text was not delivered.
- If the read stops later, after it has written its temporary file, nothing stays: the purge removes that name too.

The deletion's evidence said that the primary store was clean, and it was not (D4 §12.6).

**Codex's probe** ended with a deletion that was only scheduled, because the scope had too few other notes. A deletion that empties a scope counts as a bulk deletion. The new test first writes four other notes.

**The other paths on F63** held the commit lock or the operations' lock for the whole publication. The deletion waited for the file there: the fault could not occur, but a disk that hung stopped every deletion.

## One mechanism for F-P42R-01 and F-GP42-03 (choice B)

`capture.still_wanted` is passed by each step that gives a committed text a name in a store: the temporary name, the final name, and the replacement in a repair. It takes the commit lock and looks again:

1. the event still has exactly this reference, and neither it nor its logical note has a tombstone;
2. for the mirror: the replica is still in use, with the same store.

Everything else is outside both locks: reads, hashes, writes and synchronization. Because the temporary name is also given under the lock, a purge sees every name that the text has. A name that comes later is refused.

| Path | Now |
| --- | --- |
| Read of a text (`reads._text`) | the look, before it had none |
| The request's own publication, primary and mirror (`ensure_published`) | the look instead of the lock for the whole time |
| Start and mirror task, in both directions (`recover_publishes`) | the same |
| A change that a later one completes, and the staging task (`publish_live`) | the same; the file is written after the operations' lock is free |
| Owner's repair, primary and mirror (`repair_payloads`) | the same; the bytes go straight to the store, without a staged copy |
| The mirror's check (`mirror.current`) | no lock; a text that was deleted meanwhile does not count as missing |
| Backup and archive | they only read; the archive's pin and the physical cut's lock hold back the purge. Unchanged |
| Offline restore and upgrade | private stores without another writer. Unchanged |

### The review's eight points

| Point | Judgment |
| --- | --- |
| 1. Reference and tombstone | Taken |
| 2. Same inode at the link | Not taken. The name is random, new, and in a directory that only the owner's account can write. The bytes were hashed in memory before they were written |
| 3. Store binding | Taken (`check_available` directly before the link) |
| 4. No replacement outside a repair | Kept. The second look at the repair list is not taken: a repair replaces only a file that is wrong or unreadable, with bytes of the canonical digest |
| 5. Mirror setting | Taken. A copy that is no longer owed is dropped without an error |
| 6. Clean up | Taken; the temporary file goes in every case |
| 7. Acknowledge after the synchronization | Kept |
| 8. `publish_live` | Taken |

**Price.** Two short looks per publication, each with one small query under the commit lock. They wait their turn behind other commits.

### Status

`status`, `backup status`, the overview line and the archive manifest no longer read a mirror file. They show what the mirror task saw last. `mirror_seen_seconds_ago` in the two status answers says how long ago that look began. Without a look since the start or since the last disable, the state is `resynchronizing`. The task looks every second when nothing hangs.

**Price.** A mirror file that disappears is seen at the next look and not at the status call. If the mirror hangs, the last good state stays, and only its age grows. I set no limit, because D4 §14.5 gives none.

## The other findings

- **F-GP42-01, right, repaired** (`mirror.py`). The owner's repair now replaces a mirror file that cannot be read. An ordinary copy still leaves it alone.
- **F-GP42-02, right, repaired** (`credentials.py`). A missing server key now has the cause `key`, for a stopped instance and before a surviving log. The gate and `owner_entry` still pass on no cause.
- **F-GP42-04, real, repaired** (`restore_command.py`). The repair wrote back an old copy of its list, so a text that had just left the list returned. It now takes off only what it repaired. The recheck still looks at the primary store only; the mirror's state is in the protection state.
- **F-GP42-05.** The hashes below are of this tree. A merge can change those of shared test files.

## The offer (Codex's probes)

1. **A vector removed before the commit: no fault.** The match was a true comparison, and the text of the label did not change. The offer keeps it and also says `stored_vector_unavailable`. This is now tested.
2. **A new record that takes a compared key before the commit: real, F-P42R-02, repaired** (`coordination.py`). The offer named the first record of the key, missed the new one, and said nothing about it (D4 §12.1 item 1). The match is now kept by key and not by record, so every record of the key that is open at the commit is named. No new try is needed.
3. The repeat that loses its first limitation stays question 1, as you asked.

## Tests and mutants

The race test cuts twelve cases at two places each. The lock test looks at every read, write, hash, synchronization, link and replacement of the same twelve cases. On F63 (`final-F63.log`; race cases limited to the read and the staging task; eight others are in `race-F63.log`, from an earlier form of the test):

- The read leaves the purged file. In the other race cases that ran there, the deletion waits for the file until the test gives up. The two repairs over other bytes came later and did not run there.
- The lock test fails for all twelve paths: eleven hold a lock while they work on files, and the read gives the name without one.
- The tests of F-GP42-01, -02 and -04, of a replaced store, and of the offer fail there too.
- The test of a disable during a copy also fails there, but this shows no fault of F63: its commit lock kept the disable out.
- The status test cannot run there, because it uses the new state.

Existing tests changed:

- `test_capture.py`: four cases still expected a raw disk error. P42 had changed that answer to `payload_unavailable{payload_io}`, and I had missed them. They now check the exact answer. They fail on F63 too.
- `test_replica.py`: two cases ask for a new mirror look before they read the status. This follows from your decision on the status.
- `test_session_capture.py`: the stand-ins have the new arguments, and the P39 case also checks the operations' lock.
- `test_objectstore.py`: the P42 repair case calls `put`, because `publish` has no repair mode any more.

**Mutants.** 24 new ones (`p42r_`), one for each new protection, and all fail as intended. Fourteen older ones had to move with the code: eleven fail as intended, and three need the socket tests. `p37r3_repair_ends_with_it` now puts the old read of the staged file back, because the repair no longer does it. `c10b_no_label_vectors` ran against one of its two tests; the other is in a module that I did not run. Five earlier P42 mutants near the change also fail. The anchor check finds no invalid one among 3,132.

## What stays open

- **F-P42R-03 · should · file work that still runs under a lock.** The mirror's staged copy is written inside the capture's commit (D4 §14.3 wants it before the acknowledgement). The physical backup reads all payloads under the commit lock for its cut. The expiry and the purge list, remove and synchronize names there. A disk that hangs in one of these, or in the link itself, still stops commits. The first two need a decision on the design; I did not build around them.
- **A start waits for the mirror.** The first look is part of the start, as before.
- **Not run here:** the socket tests of `test_replica` and of the image and routing modules. The sandbox has no Unix sockets for them. This matters for `ReplicaCases`, `ReplicaMirrorCases` and `ReplicaArchiveCase`, and for the mutants `c15b_startup_ignores_mirror`, `c15b_ignore_mirror_in_protection` and `c15b_no_resync_exit`. Their anchors are adapted, but only a run outside can confirm them.
- **Weak points for the reviewer:** the wait for the commit lock from inside a read; `purge.resynchronized` after a look that began before the lock; the answer `no_event` for a text that is deleted during its read.

## Closing answers

- **Material findings:** F-P42R-01 (must, repaired), F-P42R-02 (should, repaired), F-P42R-03 (should, open).
- **Realized results with null envelope:** none. This piece measures nothing.
- **Variants:** keeping the match by key, against preparing the offer again; the first is shorter and needs no second model call. Dropping a mirror copy silently after a disable, against `replica_unavailable`; the first, because no copy is owed.
- **D1/D2 tensions:** searched in the offer's similarity criterion and in the deletion evidence. None found. Not reached: retrieval and the index.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `d272c809d623c13870de947be4dc5fc67e4c14a391fc8abadd6cc1ea71d72fc9` |
| `src/upms/capture.py` | `6b66cad27a56cc6bcef9f1ad797b072734f6e59323193beb47910549efb1599a` |
| `src/upms/coordination.py` | `29e35a0bb1cc6a154debfbebbc4dc694d6fa02f95cb6d5f64603d4b24089887f` |
| `src/upms/credentials.py` | `c995c184d384ef3495181f14d4a3589a4118da53084e044c0d433395b4563ab5` |
| `src/upms/daemon.py` | `0d51a6439531f468252a32ab609f4c3593fa7fb6511f4813e6b9718ed1ce9af4` |
| `src/upms/lifecycle.py` | `10c20278f51ea126cecb7c39fc4d1a53a591e9625300c23257c0294161ea0169` |
| `src/upms/logged.py` | `d5bac4cbd1cb6f72547df6c06fc4798bee7751743b7ec89a2d8edb64e726e6aa` |
| `src/upms/mirror.py` | `de876e45406daa4cb794ce687fa4e12b776ab77b43290c42a8e1a91ec44a3780` |
| `src/upms/objectstore.py` | `3967be3eaf1ed0358bfaa70a691773cfc42844f03244db7bbd502ccc52770f6f` |
| `src/upms/physical_restore.py` | `6ac770983cf64ff19a948c56bb181831c1810dd5fcbb50aed32a2ca6c313a5c3` |
| `src/upms/reads.py` | `d52e1bc2d65dbe248d18c59b463fd5cc41573b17a52eb0706e28d8968e9529c5` |
| `src/upms/restore.py` | `1bdd4f3613ffe06e4021cb31deea40e37103883a5ea70d4afdef72ee4f38a2dd` |
| `src/upms/restore_command.py` | `fdd37fde8c047e43be729892acf4e1f6ac1b768eab30abffec33c62a51206690` |
| `tests/review_mutants.py` | `5c35139b157ed9aa8b592f6096d480e99a3db1d10ecc1ec39494f5571d99637c` |
| `tests/test_capture.py` | `0c4257cf99eb03394270ca316934b74f694632c8b50b2ffd78c5cc761988c54e` |
| `tests/test_deletion.py` | `e975ec5173535f4fe5ead7852579e4a3a8e3e5d789212838342806ebd164ab68` |
| `tests/test_increment10b_db.py` | `fe6a78c894c0afb521bf19210c2d091b4228b50109460157512bb277a11bf6cf` |
| `tests/test_objectstore.py` | `f9594101a7f6cdead125f0e0268a4b88289eea5b2c6065f00b106ba1f718d856` |
| `tests/test_replica.py` | `ad859aff5c6885ce246208e097c3bbbf6e4cde9ae0da33fbe415ff9705f60746` |
| `tests/test_restore_assembly.py` | `ef35b2ebc515a37fa1141aba0d6aa35cd0570dc6615e107456869a350f6e3050` |
| `tests/test_session_capture.py` | `7055c09196dd8cebf315ce1e31bcce4e3eaa714a1d4d2a9c147714968d383c45` |
