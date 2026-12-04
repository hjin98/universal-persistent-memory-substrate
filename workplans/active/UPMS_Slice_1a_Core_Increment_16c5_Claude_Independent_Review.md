# Independent review: increment 16c-5, deletion and recovery rules of D4 0.74

- **Reviewer:** Claude Opus 5.5 (Anthropic family). The code's author is GPT-6.2 Sol (OpenAI family).
- **Commit:** `982ebaee454451eb75bd8a08d0531d8d40d56787` on `6a333a8`, branch `upms-increment-16c5`. SSDP 7.2.1.
- **Authority:** D-206: D4 0.74, evidence 1.76, core and annex 6.32.
- **Verdict: NO-PASS.** Three High findings. The first is new. The second and third are existing faults that this increment makes much worse.

**SERIOUS CHALLENGE: none.** The two candidates the author raised are judged at the end.

## What holds

I tried to break these and could not.

- **Parts.** An entry applies whole or not at all. Parts are bound to one attempt by its fresh `result_id` and by position, count and digest, so an abandoned attempt's parts cannot be taken for a later one's. Start-up and restore ignore parts that no entry names. A damaged part refuses the restore.
- **Live-store key removal.** A key stays through a failed surface, an unfinished segment and an archive pin. After the purge its row holds an empty key, and later archives hold no copy. Scope-key rotation skips the emptied rows.
- **Payload repair.** It puts back only untombstoned units whose recorded and archived digests agree, after the archive's signature and the kit's instance are checked. It lifts no containment.
- **Reissue.** I ran six of the nine kinds end to end (restriction tag, session grant, redaction, retraction, cancellation, backup configuration). The author's tests cover permission and scope configuration. Each runs as the old request's principal and session through ordinary validation. `restore_review` was read only.
- **Migration 0030.** The migration tests pass. Existing `destroy_pending` rows are emptied on the next controller pass without an archive pin. This upgrade path was read, not run.

## Findings

### F-16C5-01 (High, demonstrated): deleted text stays recoverable from a base backup that the deletion does not list

`src/upms/db/migrations/0030_wrapped_key_custody.sql:22-37`; `src/upms/replica_backup.py:383`; the copy queries in `keys.py` and `deletion.py` that use `key_rewrite_position`.

Only `canonical.key_inventory` is rewritten before a base backup, and a base taken after the rewrite is then not counted as a copy. I purged a unit, ran the rewrite (it returned true), forced a checkpoint and searched the data files, which a base backup copies:

| Case | The wrapped key is still in |
| --- | --- |
| Control | nowhere |
| (a) The deleted unit was a correction's replacement | `upms_meta.lifecycle_stage` |
| (b) `ANALYZE` ran before the purge, as autovacuum does by itself | `pg_statistic`, and it is readable in `pg_stats` |
| (c) Another connection held a transaction that had written and was idle between statements | `canonical.key_inventory` itself |

**(a) is the worst.** The same dead row holds the replacement's sealed text. With the deletion `managed_complete` and the key `destroyed`, the bytes found in the files decrypted, under the live scope key, to the deleted sentence. Each base is stored with a copy of the scope keys. A redaction's replacement takes the same path.

(b) breaks the live-store rule too: a live catalogue still holds the key. In (c) the guard checks `backend_xmin`, but a transaction with only a `backend_xid` also makes `CLUSTER` keep recently dead rows.

**Authority:** evidence Q4-2 ("the base taken after the rewrite holds none"; mutant "a physical copy that holds the bytes unlisted"); D4 §15 ("the wrapped key is removed from the live store"); D4 §12.6, completion. At `6a333a8` such a base was listed, so this is a regression.

**Repair:** rewrite `upms_meta.lifecycle_stage` with the key table; set the statistics target of both `wrapped_key` columns and of `sealed` to 0, and remove the existing statistics rows and their dead versions; refuse the rewrite while another backend has a `backend_xid`. Test by searching every file of the base for the key in all three cases.

### F-16C5-02 (High, demonstrated): after a large deletion, the purge controller blocks every commit until the archives rotate

`src/upms/keys.py:527` (`destroy_retired`, per-key loop), `:504`, `:556`.

While an archive that holds the units still exists, each controller pass re-examines every pending key inside one transaction, under the commit lock. For each key, `_attested_unit_copies` expands the deletion's whole unit list, so the cost grows with the square of the deletion's size. A pass starts 0.25 s after the last one ends.

| Units deleted | One pass | Slowest concurrent capture |
| --- | --- | --- |
| 3,000 | 2.0 s | 2.1 s |
| 12,000 | 20 s | 20 s |
| 100,000 | stopped unfinished after more than 10 minutes, about a third through by its temporary-file count | blocked throughout |

Releases commit through the same lock, so recall waits too. This lasts days, because a daily archive rotates slowly. Evidence BULK-1 and T84 name the 100,000-revision envelope. The author's scale test stops at the barrier, has no key rows and never purges.

The loop exists at `6a333a8`, where one deletion could not exceed a 1 MiB manifest. This increment removes that limit.

**Authority:** D4 §12.7 (purge within its targets beside serving); core §14.2, retrieval latency and the envelope.

**Repair:** decide copies per deletion or with one set query, outside the commit lock, and commit only the keys that can be finished, in bounded batches. Extend the scale test to `purged_live` and one later pass, with captures running.

### F-16C5-03 (High, demonstrated): a log-copy outage makes a due bulk deletion grow the recovery log without bound

`src/upms/purge.py:417`; `src/upms/recovery_log.py:518-533`.

The controller gives each attempt a new request identity. With the log copy unreachable, each pass appends another 1 MiB part, which stays in the log for good. Eight passes took the log from 2 to 10 MiB, at about 0.4 s a pass plus the 0.25 s wait, which is several GiB an hour. The log is read whole on each append, so everything slows with it. When the copy returned, the deletion applied once, so no deletion is lost or doubled.

Below 1 MiB the same happens with whole entries, and that part exists at `6a333a8`.

**Authority:** D4 §14.2, outage ("a retry with the same `request_id` returns `pending`"; later log-writing operations queue behind); Q4-1 (l).

**Repair:** one stable request identity per deletion and decision, and no new part or entry while earlier log records are unsent. Reuse an interrupted attempt's durable parts, or wait.

### F-16C5-04 (Medium, demonstrated): one 100,000-unit deletion makes every later capture about five times slower

`src/upms/recovery_log.py` `authenticated_prefix`; `src/upms/logged.py:430`.

Each capture reads, authenticates and reassembles the whole log twice. After one such deletion the log is 33 MiB and the median capture went from 0.17 s to 0.82 s, for good, since the log is not pruned. Memory reached 627 MB.

**Repair:** keep the undecided request references in memory, and assemble a large entry's state only when it is used.

### F-16C5-05 (Medium, demonstrated): a reissued redaction is reported applied but is not finished

`src/upms/restore.py:1206`.

The ordinary path calls `Barrier.finish`, which publishes the replacement's payload and waits for the fence. The reissue path does not. After a reissue the replacement's object was unpublished and the barrier unacknowledged. An archive build in that state fails with `archive_failed`, part `payloads` (this is what breaks F-16C5-07's test), so backups fail until `upmsd` restarts. Reissued retractions, tags and grants also return before their fence.

**Authority:** D4 §12.5 ("acknowledges only after both are durable and the fence is complete"); §14.4 step 3 ("the ordinary path").

**Repair:** run the kind's ordinary completion before the reissue returns, on a repeated delivery as well.

### F-16C5-06 (Medium, demonstrated in part): a damaged payload cannot be repaired, and it stops the others

`src/upms/restore_command.py:384-395`.

Start-up lists a payload whose committed object has a flipped bit. The repair then raises `ObjectConflict`, which is not a structured refusal, and leaves the remaining listed payloads unrepaired. From reading: with the replica enabled, the repair does not write the mirror, which lacks the payload until the next start.

**Authority:** D4 §8.2 step 7 ("puts back only payloads that are listed as unavailable").

**Repair:** under the commit lock, move aside a listed object whose digest is wrong, then publish the verified bytes and copy them to the mirror.

### F-16C5-07 (Medium, demonstrated): the increment's own test module fails when run whole

`tests/test_increment16c5_db.py`, `RestoreRules`.

`test_T04_X12_A3…` leaves an unpublished replacement in the shared store, so `test_X17…` fails after it, every time. X17 passes alone, which is how the author ran it.

**Repair:** finish the redaction in the fixture.

### F-16C5-08 (Medium, from reading): a failing base backup repeats the table rewrite every 15 s

`src/upms/replica_backup.py:377-397`.

If `pg_basebackup` fails after the rewrite, the next tick takes the exclusive lock, rewrites the table and forces a new WAL segment again, and leaves three more staged inventory rows. The rows and the retry existed before. The rewrite and the segment are new.

**Repair:** back off after a failure, and reuse the last rewrite while no key has been removed since.

### F-16C5-09 (Medium, owed): reissue of a bulk deletion is not built

BK-10 (c) requires it, with a fresh preview, confirmation and `execute_at`. See the next section.

## The kinds the author could not build

1. **A correction with a replacement.** The text is in no log entry, so after a restore without its stage nothing can reissue it. D4 §14.4 step 3 and §14.1 do leave this unsaid. It endangers nothing: the owner can set the entry aside and correct again. D4 should say that this reissue is refused with that advice. **A wording gap, not a SERIOUS CHALLENGE.**
2. **A bulk deletion.** D4 is sufficient: "over the same targets", "a fresh preview and confirmation", "a new `execute_at`". The logged target list becomes an explicit selection. One point is open: a plan that matched 100 units or fewer would lose its delay. Keeping the old entry's bulk class is the safe reading. **Buildable, so owed.**

## Tests

- The changed shared fixtures follow the new authority. `test_replica`'s "still lists historical custody" test now asserts the opposite of its name, and its `all(...)` checks also pass on an empty list. It is where F-16C5-01's regression was guarded.
- Q4-2's base search uses a plain capture, with no correction, no `ANALYZE` and no idle writer, so it passes with F-16C5-01 present.
- The multi-part barrier at scale has no payloads, keys or purge.

## Recorded limits

- **The rewrite's lock.** It took 0.5 s for 100,000 keys and 4.8 s for a million, and blocks every reader of keys meanwhile. It fails at once if any reader holds the table: about half the attempts failed with readers busy half the time. It retries every 15 s.
- **Preview time.** A 100,000-unit preview took 137 s over 21 pages. Any capture into the scope meanwhile invalidates it, by D4's rule.
- **Standby order.** With the replica enabled, the key leaves in the purge commit, before the standby's replay is confirmed. The payload is gone by then, so nothing needs the key.

## What ran

Loopback PostgreSQL 16.15, one process at a time, `nice -n 19`. `systemd-run` was not used. Probes and logs are in `.dev/wip/i16c/review16c5/`.

| Run | Result |
| --- | --- |
| `test_recovery_log`, `test_logged`, `test_deletion`, `test_keys`, `test_migrate` | 116 passed |
| Increment module: `PartWireTests`, `ArchiveKeyExit`, `RestoreRules` | 8 run, 1 error (F-16C5-07), 1 skipped |
| `RestoreRules` with `RestoreParts` | 7 run, the same error |
| `SmallDeletionControls`, `ContainedRepair`, `CopyClosures`, `HiddenCopyRestore`, the saturated-rebuild test | 7 passed |
| `probe_rewrite`, `probe_scale`, `probe_outage`, `probe_reissue`, `probe_repair`, `probe_cluster` | as stated above |

The 100,000-unit probe used event and key rows without payload objects. It was stopped, so its last row above is a lower bound.

**A slip of mine:** for a few minutes two scratch files (`probe_scale.py`, `scale.log`) lay untracked in the worktree's root. I moved them out. No tracked file changed, and `git status` is clean.

## Not covered

- Tests that need Unix sockets: `PhysicalKeyExit`, `RepairPayloads`, the replica log service and the replica modules. The base-backup findings come from the same data files and the same SQL function, not from a `pg_basebackup` run.
- `test_restore`, `test_restore_assembly`, `test_backup`, `test_archive_ops`, `test_capture`, `test_lifecycle` and the mutants were not rerun.
- A purge of 100,000 real payload objects, an upgrade of a live version-24 instance with pending keys, and a remote or hostile archive.

## SHA-256 of the changed files

```
f2879eacabab2099c41ec6cb718f5909c9377f0072ae19e266a1b49ac3fc2703  src/upms/authz.py
7b49160070cf9b3e29c74f214318cb3ecd4557507127d1b82acab0607d09ea1c  src/upms/cli.py
d6187006f2189f54aef81a4ac5ced1938fd038cd04ed1d246695b7ae171b6ace  src/upms/daemon.py
74dfc2e110abdc47c384cf2860de76057ddf3c48e2f06e2fb1544335008c0f67  src/upms/db/migrate.py
3efc9f441ff2a64e5be04a0628bb1f28dac444bf75ae656391560891f47213b9  src/upms/db/migrations/0030_wrapped_key_custody.sql
becd88c4a0281cb1b4a7de0b1428f02ef6bba6c495cbc73c22891b006e6fea0f  src/upms/deletion.py
f31e4596480da7e86590f541b95547315ab09fb8bb7153dfe377bb9b4493c12b  src/upms/keys.py
c633124315cf76b44b560a5c02cbfe468dbb10f8a84fb2e9c549242c8c76a0e3  src/upms/lifecycle.py
1c0fd01800f782d50fd5e83d40736f1be5a3268a934090851450eda803462f37  src/upms/logged.py
ca603351c8191eaab5261d97fa95ead1da25a002fd6048d740c2ace65ccd8591  src/upms/purge.py
e3191c97634e412aa5549a4b2af0e971070c222775bc00b931060d9c05cd13bf  src/upms/recovery_log.py
096fdba0dbe07224c29df39889826e6008c0f1a0c78c1302b8c5f3a44583dd71  src/upms/replica_backup.py
14287eab40ff84b3f528168c975fda0e510d65f082aa61e4e6d7683f5e4c47a4  src/upms/restore.py
f19846e3d6702a6b7f5e22d82bc98fe273cc1612224af3a7ca25e22e78b109ee  src/upms/restore_command.py
8504728dd77d89c56dcdb53f73a564536146d4a8dbf3f562487b65176e03c4b4  tests/pgcluster.py
c153a973dd7f2a873c4dd940bc01b73a997e71a204ef5d0329564d71cbed9b36  tests/review_mutants.py
5f30ed8a736e4f03bd2d18db1c06c57e9d5213f4a57bb5b02ae22f74a25456ef  tests/review_mutants_result_increment_16c5.md
114e3ffe78f727a13716bd6b5b1e9be94f7534bb295d0726d7212f0f504e8f64  tests/test_archive_ops.py
1af75d7322e1ce79599b52e84ed96ebc55d7ab2b6ce566d03651acedba050554  tests/test_deletion.py
a059e3acacc785267884f06a734a00406ffa41181d2526aef8d6c727364740e8  tests/test_increment16b_db.py
0a6180ae084d4bce795f4ed5ff5b18bce435eab905e1d45e0940c10d20feccaa  tests/test_increment16c5_db.py
3f8a886c3f192f23c50bc1e77a084c239ff67d2ea2826067d06175eb9c43de91  tests/test_replica.py
```
