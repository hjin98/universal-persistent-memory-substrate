# P37R · second round of P37 · 25 December 2026

SSDP 7.2.1, D4. Author: Claude (Opus 5.6). Not reviewed yet. Source: `UPMS_Increment_16c_Boost_P37_Sol_Review_2026-12-25.md`. No contract, schema or `worker.py`, `release.py`, `restore.py` was changed.

## Repaired

1. **F-B23-02.** A checkpoint read the scope key's reference before the commit and sealed with it inside the commit. It now reads the reference inside its commit. A failure of the KMS came out as a plain exception and closed the connection. One small guard (`capture._kms_answers`) now turns both kinds into `payload_unavailable`, reason `kms` or `key`. It covers the first wrap, the second wrap after a rotation, and the whole commit. The commit needs it because the stored result has a new key too, a third place that the review did not name. A refused request leaves no event and no result. A staged object, which expires, and the record of the language attempt can remain.
   - Test: over the daemon's own frame loop, each call to the KMS during a note and during a checkpoint fails in turn, with and without a rotation just before the commit. The connection answers, the same request then commits, and a third sending gives the same revision. There is one event each time. With the old scope key destroyed too, a note is refused once (`key`) and a checkpoint commits at once.
2. **F-B23-03.** The order is now the last attempt's position, or for a note without an attempt its own commit position. **Both are on one scale:** `Txn.insert` gives every row the position that `Committer._begin` takes from the tenant's one counter, `last_position`, and the manifest and the record are both written that way. An archive carries that counter with the rows. So only the notes that came before a failed attempt go before its next turn, and their number is finite.
   - Test: a note comes before every turn and the failed note is always due. The turns are 0, 1, 0, 2, 3, 0 (0 is the failed one).
3. **F-B23-06.** The blocked read is held by a gate. The other note's read must begin within twice the read's limit (4 s in the test), and it is finished while the gate is still closed. After the gate opens, the late result is not opened, and the next turn reads the file again. In the overlap test each reply now carries the time at which it was seen, and that time is compared with the commit. The sender is still let go soon after the commits, so the test does not hold a barrier to its full 2 s.
4. **F-B23-01, order only.** `read_edits` fetches the sealed edits and the key row before it unwraps. `render_input` fetches both files, both key rows and the edits before the first key. A search page opens each text in a function of its own, so only the excerpt is left when the source is looked up and read. History reads a checkpoint once. All three files are shorter than before.
5. **F-B23-04.** Two sentences in I-188 of the README. The sentence on the order of turns there was made true again.

## Remaining places of F-B23-01

Line numbers are those of this tree. "Held" is what is open; "awaited" is what can stall.

| Place | Held | Awaited |
|---|---|---|
| `e2.py:108–138` | unit key, whole payload | tag, declaration and readability SQL |
| `e2.py:152` | extracted value | the rendering's rows and files |
| `e2.py:199`, `index.py:684`, `:687`, `:719`, `:830` | E1/E2 index key lease | SQL for encrypted bodies |
| `capture.py:627–753` | opened source and rendering text, edits | a new connection, quota and eligibility SQL, the manifest's commit with the commit lock, the identifier |
| `capture.py:181`, `:192`, `committer.py:216`, `lifecycle.py:299`, `index_jobs.py:127`, `:223` | a new or unwrapped data key | the KMS's file while it wraps |
| `lifecycle.py:204–209`, then `stage` `:290–308` | redacted text (`Prepared.stage`) | purge discovery, staging SQL, commit lock and commit |
| `lifecycle.py:264–288`, then `:216` and `stage` | source text, new rendering | coordination and quota SQL, staging, commit |
| `lifecycle.py:443–472` | opened replacement (`data`) | all canonical SQL of the publication and its commit |
| `reads.py:438–453` | whole opened text | coverage, tier and readability SQL, end of the snapshot |
| `checkpoint.py:112`, `:167–186` | opened checkpoint | readability SQL for each reference |
| `history.py:175–236`, `:313–320` | a revision's text | control and deletion SQL, the replacement's read |
| `committer.py:195–228` (`Txn.unit_key`) | unit keys until the transaction ends | later SQL, the result's sealing, COMMIT |
| `index_jobs.py:1042–1049` with `release.py:330–352` | `upmsd`'s copy of the worker's key | the commit lock and a write on another connection |
| `index_jobs.py:361–376` | unit key, declarations | declaration and readability SQL |
| `index_jobs.py:1066–1090`, `:1119` | opened fields or edits | only the end of the read transaction |
| `index_jobs.py:668` with `coordination.py:182–193`, `hub_storage.py:80–103` | index or hub key, registry or hub text | SQL of the rotation |
| `search.py:845–849`, `:858` | whole source payload | the rendering's rows; the next note's file |
| `search.py:2722–2744` | whole payload of a proposal | source and edit SQL; the next proposal's file |
| `search.py:2592` | whole payload of a hit | the next hit's file |
| `coordination.py:203–226` | index key | registry and quota SQL |
| `coordination.py:979–987` | opened record | the key's row and later rows |
| `label_index.py:141–143` | opened labels | the end of the snapshot, the model |
| `purge.py:221`, `similarity.py:348–361` | segment or index key, postings or vectors | span SQL |
| `overview.py:90–92` | opened note, excerpt | the hub's SQL |

The review named these: both `e2.py` rows, the index leases, `capture.py:627–753`, the wraps, the redaction's text, `lifecycle.py:443–472`, `reads.py`, `Txn.unit_key` and the worker's lease. I found the others by reading the calls that unwrap or open. I probed none of them. Assembled answers are left out (R-14). `backup`, `archive`, `restore`, `upgrade` and `worker.py` were not searched.

## Findings

- **F-P37R-01, open, outside this piece.** The same outage still closes the connection for `correct`, `redact`, `add_restriction_tag` and `set_session_grant`. A probe with a failing `kms.wrap` got no reply from any of the four (`lifecycle.py:299`, `committer.py:216`). Every operation that stores a result has the second cause.
- **F-P37R-02, open, older than this piece.** `test_checkpoint_expand_continues_the_projected_document` is unstable. With the source before this piece it failed in 2 of 8 runs, with `budget_limited`. With this piece it failed in 2 of 8 repeats, and in 2 of the 3 runs before them. The cause was not looked for.
- **F-P37R-03, open, older than this piece.** `test_D193_within_the_re_issue_margin_the_allowance_is_the_owners_escalation` failed once in its module run (allowance 547). In 60 repeats each it failed twice with the source before this piece and never with this one. The sizes of its page vary from build to build by more than the test allows for.
- `read_edits` has no statement limit of its own any more, because no key is held during its SQL. E1 still sets one around it. E2, search and the build's fields have only what their connection has, which can be none. That was so before for the rows of the source and of the key.
- `rewrap` is shared with corrections and redactions, so a failing second wrap is typed there too. No test here covers that path.

## Runs

TCP, nice 19, at most two test processes. Each module ran once on the final code.

| Module | Tests | Result |
|---|---|---|
| `test_session_capture` | 41 | 1 failure (F-P37R-02), 1 skipped |
| `test_increment11b_db` | 62 | 1 failure (F-P37R-03) |
| `test_large_capture_db` | 37 | passed, 2 skipped (Unix sockets) |
| `test_worker_leases_db` | 49 | passed |
| `test_search_waiting_db` | 70 | passed, 1 skipped |
| `test_increment16c6a_db` | 78 | passed |
| `test_index_e2`, `test_keys`, `test_lifecycle` | 26, 24, 24 | passed, 2 skipped in the last |
| `test_increment11e_db`, `test_capture`, `test_committer`, `test_logged` | 17, 27, 23, 21 | passed |

Mutants: all 11 new `p37r_` ones fail at an intended assertion. Three older ones had to follow the changed text (`p37_lost_key_untyped`, `p37_oldest_first`, `p37_untried_last`). They and the two older ones of the read test fail as intended. Anchors: 2855 definitions, 0 invalid.

The mutant for the overlap test fails a barrier 0.2 s after its commit. The former test would probably have caught that too, because its hole opened only on a slow host. The new save test takes about 40 s.

## Answers

- **Realized results and null envelope.** Only synthetic tests and one probe were run and read. No gate evidence. Examined: the changed paths, the affected modules above, and the list of point 4 by reading. Not examined: owner data, a live KMS, real stalled disks, Unix-socket cases, timing at scale, the full suite.
- **Variants.** One design for each repair. The save test was changed once after its first run (it disturbed the replays too). The product code was not changed after a test result. Mutants: 11 new and 5 older ones. Selection: the smallest change that meets the brief. No held-out data.
- **D1/D2 tensions.** No judgment here rests on D1 or D2, so no search for recorded tensions was made. §§8.3, 9.6, 13.2 and 15 are D4. Not reached: other branches and outside records.

## Files (SHA-256)

- `src/upms/capture.py` `97009835adf6ab104aeb170eef4c8de5d6d2c6f7f9e9e379c7bb61042ddcac90`
- `src/upms/deferred_language.py` `0a757fe4ea0c177a3977a03da37e171e37a727c866d2fde4d0fd96c38a06dc31`
- `src/upms/history.py` `3cda4e87b7370ecedb8e086c92ed38f746fabe5449271b8d838034b32f659fae`
- `src/upms/index_jobs.py` `99ddf2c822640cd70fedc73951b99e19d79d9047214daf2e06e2510c20be9f52`
- `src/upms/search.py` `4b19b6e53aea6998b66b2013db532045b15a46226f4fe41a058d9b4beb47b6e1`
- `src/upms/README.md` `14ec90d9512888d7952bc41c300020162130f09e5d99f202546977841f28092d`
- `tests/review_mutants.py` `9706599261b8c5774a0d6dd751be41ec97ed1e5495630b4d7189ae32a10e38be`
- `tests/test_index_e2.py` `bfd6c88c040d238b6e880220eedbc9d237d88587214b4dccb1f05e11d363650c`
- `tests/test_large_capture_db.py` `b723a7dddf93defffc48db767fc7b6ef07f7bc4cfbaeb6afa32b60dafa598acc`
- `tests/test_session_capture.py` `63e2d81ae5c82deeeb5ab961a134565ababcab3446b10f0ea61277eea3cd947d`
- `tests/test_worker_leases_db.py` `a807b3812920d383eb0f0e0cff208b4ab7dbc8994e2e016e6af9d3a56b69f1b2`
