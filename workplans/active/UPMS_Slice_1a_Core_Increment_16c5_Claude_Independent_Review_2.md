# Independent review, round two: increment 16c-5 repairs

- **Reviewer:** Claude Opus 5.5 (Anthropic family). The code's author is GPT-6.2 Sol (OpenAI family).
- **Commit:** `4729179f85806bb2f969453039b30017ddcbecf5`, changes to `982ebae`. SSDP 7.2.1.
- **Authority:** D4 0.77 and evidence 1.79 (D-208).
- **Verdict: NO-PASS.** Eight of the nine findings are closed. Two small defects remain to repair: one new, one left from F-16C5-01.

**SERIOUS CHALLENGE: none.**

## The nine findings

| Finding | State | Evidence |
| --- | --- | --- |
| 01 key and text left in a later base | **Closed but for F-16C5R1-02** | My three cases rerun: statistics and the stage table hold nothing after the rewrite. With an idle writer the rewrite now refuses, and the base stays listed. The deleted sentence is no longer in the files. |
| 02 purge blocks commits | Closed | 12,000 units: the slowest concurrent capture is 0.23 s (it was 20 s). A pass with the archive held takes 0.04 s. |
| 03 log growth in an outage | Closed | The log stays at 3 MiB over eight passes (it grew 1 MiB a pass). One barrier when the copy returns. |
| 04 slower captures | Closed | 12,000 units: 0.06 s after the purge. Captures no longer read the log. |
| 05 unfinished reissue | Closed | Author's test rerun; code read. |
| 06 damaged payload | Closed | Author's test rerun; mirror copy read. |
| 07 module order | Closed | `RestoreRules` passes whole. |
| 08 base retry | Closed | Read; the replica test was not run. |
| 09 bulk reissue | Closed | Author's tests rerun: exact targets, kept bulk class, new `execute_at`. |

## Findings

### F-16C5R1-01 (High, demonstrated, new): a due deletion can stay `scheduled` for ever

`src/upms/purge.py:438`. The controller now uses one fixed request identity per deletion and operation. Once that identity has a stored result that is not a commit, each later pass gets the old result back and does nothing.

**Scenario.** A restore leaves the barrier of a due deletion undecided. The owner sets it aside. The schedule still stands, so the controller should run it. Four passes left it `scheduled`, past due, with no error. A cancellation is refused `deletion_too_late`. The content that the owner confirmed for deletion stays served, and nothing says so. A barrier voided by a change that is undone before the next pass ends the same way (from reading).

**Authority:** D4 §12.6 (at `execute_at` the deletion is cancelled or "its barrier commits").

**Repair:** keep the identity while its attempt is pending or unsent, and take a new one after a terminal result other than a commit. Test both scenarios.

### F-16C5R1-02 (Medium, demonstrated): the rewrite guard misses a writer in another database

`src/upms/db/migrations/0032_physical_custody.sql`, guard in `rewrite_key_inventory`. PostgreSQL's snapshot horizon counts transactions of every database in the cluster, but the guard looks only at the current one. With a writer idle in database `postgres`, the rewrite returned true and the purged key was still in `key_inventory`, so the next base would hold it unlisted. From reading, a writer that ends between the statement's snapshot and the guard has the same effect. An ordinary instance rarely has such a writer, but the claim made is that the key is gone.

**Authority:** Q4-2; D4 §15.

**Repair:** also require that the rewriting transaction's own horizon is its own transaction: call `pg_current_xact_id()`, then check `backend_xmin = backend_xid` for `pg_backend_pid()`. I confirmed that this is true with nothing else running and false with the other-database writer. It covers the race too. Keep the slot and prepared-transaction checks.

## What I attacked without a finding

- **Purge batches.** Work is reported complete only when no unit is pending, and every path that sets a barrier fills the work table in the same transaction. Migration and archive import fill it for older deletions. The key and custody cursors wrap round, so nothing is skipped for good.
- **Log parts.** A resumed attempt keeps its `result_id` and positions, and the commit re-checks authorization and the preview. Parts of an abandoned attempt are named by no entry.
- **Old proofs.** Upgrading clears them, and so does importing an archive older than schema 32.
- **Interrupted upgrade.** The migration stays `running`, the instance does not serve, and the next run resumes.
- **Bulk confirmation.** The token is bound to the new request's identity, the owner and the exact targets.

## The 5.5 s barrier

**A stated limit is enough.** D4 §14.2 requires one barrier for every target, and no rule bounds that commit. The 2 s fence deadline starts after it. It happens once per whole-scope deletion at the envelope, so it does not move the retrieval p95. State it beside the envelope.

## Reissue with a lost replacement

**The refusal is safe:** nothing is logged, the entry stays unresolved and its scope stays contained. The later set-aside needs a warning. It applies no redaction, so if the original's payload is repaired afterwards, the text the owner asked to remove is served again. I would write:

> If the replacement text of a correction or redaction can no longer be recovered, `--reissue` is refused with `payload_unavailable{reason: reissue_replacement_lost}` and changes nothing: the entry stays unresolved and its scope contained until the owner sets it aside. Setting it aside applies neither the correction nor the redaction. The owner is told that the original stays in force, and that its text can be served again once its payload is available, and corrects, redacts or deletes it by a new request.

The command does not show that warning yet. That can follow D4.

## Recorded limits

- **The rewrite** now locks twelve tables, segment bodies included. 400 MiB of bodies took 3.4 s, with every read blocked, and wrote 429 MiB of WAL, once a day.
- **An upgrade** needs no other transaction open in the database, and is refused otherwise.
- **Undecided duplicate confirmation.** Reissuing one fails with an internal error after the disposition, since its entry names no targets (from reading). The owner can delete afresh.
- **Staged correction text** can expire if `upmsd` crashes between the disposition and the new request (from reading).

## What ran and what did not

Loopback PostgreSQL, one process at a time, `nice -n 19`. Probes and logs are beside this file. My earlier probes for the three High findings were rerun, with two new ones (`probe_stuck`, `probe_more`). Author's `Reissue`, `CatalogueMigration`, `BoundedWork`, `RestoreRules`, `ContainedRepair` and `test_migrate`: 27 passed.

**Not examined:** tests that need Unix sockets (real base backups, replica, command line), the other suites, the mutants, the 100,000-unit run (the author's figures are used), an upgrade of a populated instance, and a physical restore across schema 32.
