# UPMS D4 0.85 Amendment 3 · Claude review of the code

23 December 2026 · SSDP 7.2.1 · D4 · Reviewer: Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code. Subject: the export of commit `27d3f4f`, judged against Amendment 3, draft 2 (`3393864e60ab3b06de8209ae7f5e11567a898e485b8da9c0ea147c4c55371ed6`), which is proposed and not ratified.

## Verdict

**NO-PASS, for one finding, F-A3C-01.** I raise no SERIOUS CHALLENGE.

The destructive part is sound as far as I examined it. I found no way for it to discard a sound part, apart from the dependent A parts that the amendment names. A damaged part no longer holds up a deletion or a correction. The survivors are offered again in every damage case I ran.

What fails is a promise about the queue. One correction rewrite that cannot finish still holds back every later correction of the tenant, in other scopes too, and A indexing in those scopes with them. The amendment says that the controller continues its other duties. Its stated limit names deletions only. A small repair closes this; so would a stated limit that the owner accepts.

## Findings

### F-A3C-01 · One stuck correction holds all later ones · contract · medium · **blocks**

- **Place.** `purge.py`, `_corrected_vectors`, lines 458–463 and 487–493. The query takes the first row of `a_rewrite` by `segment_id`, with `LIMIT 1`. After a failure the next tick takes the same row.
- **Case, run in one scope.** Two corrections, on two A parts. I damaged the stored wrap of the part with the smaller identity. After 60 ticks both rows were still queued, although the second part was sound and its key could be read. An A append was refused with `purge_priority`.
- **Case, run in two scopes.** I wrote the queue rows of a correction in both scopes by hand. The first part had a damaged wrap, and its scope was contained. After 60 ticks the healthy scope was still waiting, and its new note could not be indexed in A. A rebuild of the contained scope was refused (`restore_unresolved`). So no command frees the healthy scope until the owner repairs the other one.
- **Case, run with a deletion.** A deletion stuck at `purge_failed` on a damaged wrap also held a sound correction for 60 ticks. `tick` calls `_corrected_vectors` only when no deletion is pending (lines 445–448).
- **Rule.** Amendment 3, point 2, third paragraph: "The controller reports the failure and continues its other duties when their dependencies are available." The next correction is such a duty.
- **Age.** The version before has the same stall: I ran the one-scope case there, and the tick itself raises. The change frees key retirement and the outbox, but not the queue.
- **Smallest repair.** Keep a cursor in the controller, as `_key_cursor` does, and move it past a row that failed. Also run one correction step when the pending deletion is in `purge_failed`. Add the two-scope case to X32. Or state the limit for corrections in the amendment and let the owner decide.

### F-A3C-02 · A requested rebuild can publish a staged part that holds the corrected note · contract · low to medium · does not block

- **Place.** `index_jobs.py`, `check_purge` (lines 735–742) and `begin` (lines 780–791).
- **Case, run.** A rebuild has staged a part with note X. X is then corrected. The rebuild goes on before the correction's cleanup. The new permission lets it through, `begin` counts the staged part as used, and publication turns it into a published part that holds the vectors of X. The version before refused this with `purge_priority`.
- **Harm.** Limited. The staged part is itself in `a_rewrite`, so a later tick rewrites it; I saw it clean afterwards. Search drops such vectors, because X is no longer in its population (by reading). With F-A3C-01 the wait can be long.
- **Rule.** The amendment allows the rebuild "using eligible surviving inputs". X is not one.
- **Smallest repair.** For a requested rebuild, leave out of `used` the building parts that stand in `a_rewrite`, with their dependents. `bind` then discards them as obsolete. Add the case to X32.

### F-A3C-03 · Failures are logged too often, or not at all · diagnosis · low · does not block

- **Too often.** The daemon waits one second after an error that leaves `tick`. A failed correction no longer leaves it, so the daemon tries again after 0.25 s. It writes one line each time: 60 ticks gave 60 lines. A lasting fault can give up to about 345,000 lines a day, each with a key-service call.
- **Not at all.** `_live` now also catches `psycopg.Error`. I made the rewrite query a table that does not exist. The deletion went to `purge_failed` with the reason `live_surface`. Nothing was logged, and `report_error` was not called. Before, the daemon logged the error class. So a fault in the program or the schema now looks like a damaged surface.
- **Form.** `purge.py` is the only module in `src/upms` that uses Python's `logging`, and I found no configuration for it. The lines reach standard error only through Python's last-resort handler, without the `upmsd:` prefix of all other lines. They carry no content.
- **Smallest repair.** Send both failures and the discards through the daemon's log function, with the error class. Write a repeated failure only when it changes, or slow the retry down.

### F-A3C-04 · X32 does not catch some mistakes · tests · low · does not block

Six of my ten single edits get through X32, five of them wholly and one in E1 and E2:

| Edit | What it breaks |
| --- | --- |
| No lease check after a failed postings read | The amendment's "while its lease is live". My own trial shows the E1 body discarded after the lease ended. |
| The same edit in `vectors` | The same rule in A. My trial did not catch it either, because an earlier lease check stops that case. |
| No savepoint around `similarity.rewrite` | One live key row stays for ever, with no segment. My trial counted 1 with the edit and 0 without. |
| Rewind to the end of the lost part instead of its start | Caught in A only. In E1 and E2 the survivor is the last note of the part, so a rewind that is too short still finds it. |
| Tail key not retired in the same transaction | A later step retires it, so the end state is the same. |
| Cached instead of fresh key for E1 and E2 | No difference that the tests can see. |

X32 also has no case for damaged summary or statistics in A, for a refusing key service during a correction, or for the pin and the crash in E1 and E2. **Repair:** add a lease that ends during the read, a count of live segment keys without a segment, and a survivor before the target in E1 and E2.

### Observation, by reading only

A long requested rebuild can now keep the correction's cleanup waiting. The cleanup only tries the worker lock, and the builder holds that lock for each batch. Before, the rebuild was refused, so the cleanup came first. The end of the rebuild replaces the old parts anyway. I did not run or time this.

## The eight questions

1. **Can a sound part be discarded?** I found no case. E1 always writes three fields for each posting. E2 writes two, three or four. The checks accept exactly these. Rewrites keep the entries as they are, and merges use the same builders. The A checks reject a vector without a span; the worker already refuses to build one. Older locators without a window number still pass. A lease that ends in the middle of a damaged read keeps the part (run, E1 and A). A timeout, a refused key or a failed unwrap keeps it (run or by reading). The E1 and E2 key comes fresh from the key service, by its version, and an unwrap is bound to the key's identity and version. Writers are kept out by the worker locks and the commit lock. Sound *dependent* A parts are discarded on purpose.
2. **Can damage still block for ever, or strand a survivor?** Not damaged bytes. I ran empty, one-byte and cut-off postings, damaged A summaries and statistics, three damaged parts with three deletions in one scope, and damage during a key rotation of E1 and E2. All deletions finished. Survivors stayed published or an append was offered. A damaged wrap still blocks until a rebuild, as the amendment says. The queue is F-A3C-01.
3. **Can something of the deleted note stay in a live table?** I found nothing. The lost body and its dependents are deleted in the same transaction as the retirement. Building parts are discarded, and orphan bodies are removed before `purged_live`. The catalog keeps identities and ranges, no content.
4. **The wider exception handling.** The transaction rolls back and a closed connection is opened again. I ran a failing statement and a killed connection in the correction step: the key-retirement step ran in every tick, no key row was left, and the next ticks finished the work. The outbox call follows it directly. It can hide a real fault and it retries fast: F-A3C-03.
5. **The new permission.** It holds only for A, for the served version, in rebuild mode, with a request pending. It cannot race with a correction that commits during a batch: the correction raises the barrier epoch, and publication refused it with `e1_barrier` (run). An active deletion still comes first. A part staged before the correction is F-A3C-02.
6. **The savepoint.** It removes the replacement key row after damage (run). The replacement key is never cached. The key service only wraps and keeps nothing (by reading). The old key is now read first, so a refusal creates no new key at all.
7. **X32.** It covers the main cases of its row and fails for the mistakes the row names. Four of my ten edits were caught outright and one in A only; five passed. See F-A3C-04.
8. **Search.** The reason stays `embedding_segment`, because `DamagedBody` is an `UpmsError` with the same fields. Two small differences: a damaged part whose lease has also ended now reports `key`, and a part with a spanless vector would now be reported as unevaluated as a whole. The current worker cannot build such a part. This answer is by reading.

## About the amendment's text

Claude wrote that text, so this is not an outside view of it.

- The limit "one failed deletion can keep a later failed one waiting" is too narrow. A failed deletion also holds all corrections, and a failed correction holds all later ones.
- "Only parts that a deletion or a correction must rewrite are at risk" leaves out the dependent A parts, which are discarded even when they are sound.
- Point 1 names only a deletion. A correction may also discard a lost part.

## What I ran

Python 3.12 and PostgreSQL over TCP, `nice -n 19`, at most three test processes. Scripts and logs are in `scratch/` of the review tree.

- X32 on the unchanged code: 13 tests, all pass.
- 20 trial cases of my own on the unchanged code. Two of them I also ran on the version before (F-A3C-01 in one scope, and F-A3C-02).
- 10 single edits against X32. Three of them I also ran against a trial of mine.
- The anchor check of the mutant registry: 2,087 definitions, none invalid.

Failed starts: one trial failed because an earlier trial in the same class had left its queue full; it passed alone. One round had no temp folder, so no test ran. The runs on the version before first failed on a broken link in my copy. I repeated all of these. The source and test files are restored, and the hashes below were checked again at the end.

## What I did not examine

- The X21 change in `test_increment16c8c_db.py`, as instructed.
- The author's own mutant campaign and the full regression; I did not repeat them.
- A production key service, a standby or mirror, live archives, real crashes of the process, and large parts or timing.
- Tests that need Unix sockets. The three reference-chunker files, which I did not open.
- Corrections in the second scope through the ordinary command; there I wrote the queue rows by hand.

## Answers for the record

**Material findings, including from tools or agents I launched.** F-A3C-01 blocks. F-A3C-02 to F-A3C-04 do not. I launched no agents.

**Realized results or gate evidence, and null envelope.** Yes. I produced and ran developer evidence for a proposed D4 change, on synthetic notes only. I examined damage of stored bodies in the three tiers, key refusal, a damaged wrap, an ended lease, database errors, several deletions, a rotation in progress, and the rebuild during a correction. I found no discarded sound part and no left-over content within that range. The areas I did not examine are listed above. This is no evidence about retrieval quality, timing or real data.

**More than one variant.** Yes. Twelve code states: the subject, the version before, and ten single edits of mine made as counterexamples. No repair was tried and no variant was selected. I chose the edits by reading the code, before I saw their results. The trial cases were written once. Two were added after the first results: the two-scope queue, and the count of key rows. The same synthetic cases served to find and to check; no held-out data exists or was used. The author reports three product states and further mutants of its own. I did not count those again. Earlier rounds are in their own records, so twelve is a lower bound for the whole line of work.

## Files judged, SHA-256

| File | SHA-256 |
| --- | --- |
| `src/upms/purge.py` | `cf20c65e37fb3cb31b4e1a9b7599c31ccf8b1273f243122f57d76abf5cf174f5` |
| `src/upms/similarity.py` | `3b79f3b3b32fdc6189eb20bdb1f3f993ea060f7636e80cc03bb02ca191df088e` |
| `src/upms/index_jobs.py` | `47ae1f9c14523c87f70c19bdccacca29267d81781f649cacb117fdb83654b107` |
| `src/upms/README.md` | `608b8563d9a47eecc4d7974d6db9389cba871d61dfa550b305ae650849663d14` |
| `tests/test_index_rebuild_db.py` | `6764832c26c3fb6ae84f5abe0996a24bd7ed0b4c0b62b5bc1f2cf7e992eb9f21` |
| `tests/test_increment16c_db.py` | `28877ffaab0092ddaa55ef8f16e63d9abf58807497932d229a738b3aa1142bec` |
| `tests/review_mutants.py` | `61c4bf55293553eae0a7a511c0d358218fe7bbe7849c9deedc25cb0049d00a45` |
