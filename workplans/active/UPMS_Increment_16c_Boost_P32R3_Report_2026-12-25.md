# Increment 16c, piece P32R3: checkpoint and overview, fourth round

Date: 25 December 2026. SSDP 7.2.1. Implementer: Claude (Opus 5.6). Not independently reviewed yet.
Source: `UPMS_Increment_16c_Boost_P32R2_Sol_Review_2026-12-25.md`, findings F-B32-01 to F-B32-06. In force: D4 0.85 and evidence 1.89 with their amendments, Amendment 12 (D-224) included. It was ratified while this piece was under way.

## Result

| Finding | Outcome |
|---|---|
| F-B32-01, search part cut by its deadline | Repaired. |
| F-B32-02, key withdrawn while the page is built | Repaired for every text a page opens. One short window stays, see "Weak points". |
| F-B32-03, key and copy kept too long | Repaired in the four files named, and in `coordination.py`, which had the same fault. |
| F-B32-04, change of the projection version | Repaired with a few lines. It has a price in time, not measured. |
| F-B32-05, stale source pages | Repaired in text and data. |
| F-B32-06, the X21 case | Repaired. The mutant is now caught. |

I checked each finding in the code and against the reviewer's probes. All six were right.

F-B28-01, F-B28-02, the bound on a slow standby or log copy, `restore.py`, `logged.py`, `release.py` and `worker.py` are untouched.

**Look at these first.**

1. **After a version change, pages may be partial more often** until the old events are seven days old. See F-B32-04.
2. **I found one more fault, in the purge.** A read with an old snapshot could put a unit's key back into the shared cache after the barrier. The purge now drops it again.
3. **Vote 8d changed the first repair.** A page cut before its position was read now names no position. Before, it named position 0.
4. **Two parts of Amendment 12 are not built here:** W-59, and a part of W-63(b). See "Amendment 12".

## What was wrong and what changed

### F-B32-01: the search part

*Wrong.* `get_context` looked only at the hub's deadline. If the search part ran out of time, the page still had a read time, a current token and the status `complete`.

*Now.* Search already gives the reason `work_budget` for this. `pack` reads that reason. Such a page has `as_of` null, no current consistency token, a watermark, and the status `cut`. Other gaps in search, such as a missing index, do not count as a deadline.

### F-B32-02: a withdrawn key

*Wrong.* A page takes the wrapped keys from its snapshot. If a deletion committed later, while the page was built, the page could still unwrap and open that text. The release was refused at the end, but the text had been opened.

*Now.* The shared key cache already notes when a barrier drops a subject. It now counts these drops. A page notes the count when it begins. Any later unwrap for a subject dropped since then stops the page. The page begins again with new rights and a new snapshot. This is the cache's own rule, not a second mechanism. It covers search hits, events, coordination records and checkpoints.

*Also, in the purge.* The purge drops the unit's key once more when it removes the wrapped copy.

### F-B32-03: keys and copies

*Wrong.* Some places held the key while they decoded the text. Some used a decrypted copy after its 60 seconds.

*Now.* One function, `lexical.open_copy`, opens the text. It lets the key go at once. It checks the deadline after opening and again after decoding. A late copy is thrown away, and one new attempt with a new key is made. If that is late too, the line is reported as unavailable. `reads._text`, `hub_storage.read_event`, `checkpoint.py` and `coordination._open` use it.

### F-B32-04: the projection version

*Wrong.* After a version change, an old stored line was served as if it had the new form. Changes known only to the old version were missing from a page that called itself current.

*Now.* A stored row carries its version. A row of another version is not used; the page reads the event's own text. Changes are listed from the outbox and no longer depend on the version. This took far less than the 80 lines allowed.

*Price.* The consumer does not project old events again. So the page reads them from their files until they leave the seven-day window. Such a page may reach its 200 ms limit and be partial. It then says so. The other choice is to project all events again. That needs an upgrade step or a migration, which this piece may not add.

### F-B32-05: stale source pages

*Wrong.* A page of sources from a stale view said nothing.

*Now.* It has the line "Overview stale and partial." in the text and the watermark in the data. Both are charged before the page is packed.

### F-B32-06: the X21 case

*Wrong.* The case passed whether or not the other hub lines waited.

*Now.* The new case has its own lines for the checkpoint and the change. It fails if they are used again while a hit waits.

## Found on the way

- **The purge** (repaired). See F-B32-02.
- **My own error** (repaired). My first version of F-B32-01 used a name that `pack` already used for something else. Every later page of a stale view then had a current token. The existing T-56 case found it in the regression. Two new mutants now guard it, and the test of F-B32-01 now reads a second page too.
- **One of my tests failed in the full run only.** Other cases of its class had filled its page. It now has a class of its own.

## Amendment 12

| Part | State |
|---|---|
| 8c, W-64 | Read in the code: met by the earlier rounds. Empty pages have the short warning too. Nothing new built. |
| 8d, W-65 | Built here: no position before it is known, no current token on a cut context. |
| 8a, 8e | Read in the code: they appear to be met. No new test. |
| Vote 5, W-59 (author at `index`) | **Not built.** Outside the six findings. |
| 8b, W-63(b) (context without a task: lead and objective only from a checkpoint that is open and readable) | **Partly not built.** Outside the six findings. |

## Weak points

- **A short window stays in F-B32-02.** If the barrier comes after the page has its key and before the next step, the opening, it is not noticed there. The release is still refused at the end.
- A page that begins again keeps its one 200 ms deadline. After four new starts it ends as `release_unavailable`.
- A withdrawn checkpoint whose file is already gone still ends as `release_revoked`.
- The check belongs to the thread of the page. An unwrap in another thread would not be covered. I found none.
- Search keeps its older rules for its own decrypted texts. Only the withdrawal check is new there.
- `hub_storage.store_event`, a writer, still holds its key during its insert. It is not a page. I left it.
- Rows stored before this piece name no version. They count as version 1.

## Tests and mutants

New tests, each named `test_p32r3_…`: three in `test_overview`, three in `test_increment16c6a_db`, one in `test_increment16c8c_db`, one in `test_committer`. One older test, `test_p32r2_no_view_that_the_deadline_cut_has_a_read_time`, now asks for what W-65 says.

**Do they fail on the old code?**

| Test | On the old code |
|---|---|
| Search part cut; stale source pages; late copies; W-65 | fail at the intended check |
| New projection version | fails at the intended check |
| Withdrawn key, four kinds | all four fail at the intended check: the text was opened |
| Purge drops the key again | fails at the intended check: the key is still cached |
| Key dropped since the read began (`test_committer`) | cannot run: `reading()` is new. Its mutant is caught. |
| X21 | passes, as it should: the finding was about the test. Its mutant is caught. |

**Mutants.** 21 new ones, `p32r3_…`. All were caught, each at an intended check. So was `a2_hub_reuses_while_hits_wait`, the one F-B32-06 names. Older mutants whose place in the code moved were pointed to the new place and run again, and all were caught. The anchor check finds 3,050 definitions and none invalid. I did not run the whole list.

Some mutants passed at first. Three needed better tests: `withdrawn_key_past_the_cache`, `cached_again_until_it_expires` and `withdrawn_key_unnoticed`, which first failed for a side reason. Two older ones, `p32r2_stale_view_with_a_time` and `p32r2_cut_view_with_a_time`, had become harmless, because the read time was cleared in two places. I made that one place.

`p32r2_shared_key_never_asked_again` is no longer caught by its overview test, because the new second attempt hides the fault there. The cache's own test catches it, so the mutant now names that test.

## Runs

At most three at a time, nice 19, on a busy host (load 20 to 28). Logs: `.dev/logs/boost/P32R3`.

**On the final code**

| Module | Tests | Result |
|---|---|---|
| `test_overview` | 79 | passed |
| `test_increment16c6a_db` | 81 | passed |
| `test_increment16c8c_db`: `ContextShares`, `AccountingCases` | 8, 7 | passed |
| `test_increment11e_db`, `_repair_db`, `_repair2_db`, `_repair3_db` | 17, 19, 11, 6 | passed |
| `test_increment11c_db` | 40 | passed |

**Before the last repair** (the name used twice, see "Found on the way"). That repair touches later pages of a cut or stale view only.

| Module | Tests | Result |
|---|---|---|
| `test_overview_replay_db` | 2 | passed |
| `test_increment16c8c_db`: `SchemaCases` | 1 | passed |
| `test_increment16c8c_db`: the seven X21 cases | 7 | passed |
| `test_increment16c7`, `test_increment16c7_db` | 5, 14 | passed |
| `test_increment16c6c` | 10 | passed |
| `test_increment16c8a` | 10 | passed |
| `test_increment16c8a_db` | 35 | 29 passed, 5 skipped, 1 error: no Unix socket here |
| `test_increment16c8d_db` | 30 | passed |
| `test_committer` | 24 | passed |
| `test_keys` | 25 | passed |
| `test_coordination` | 20 | passed |
| `test_session_capture` | 46 | passed, 1 skipped |
| `test_deletion` | 52 | passed |
| `test_lifecycle` | 24 | passed, 2 skipped |
| `test_large_capture_db` | 40 | passed, 2 skipped |
| `test_skeleton` | 38 | passed, 1 skipped |
| `test_index` | 45 | passed, 1 skipped |

I did not look into the reasons of the skipped tests.

Not run: the full suite, the long cases T97, T155 and T168 of `test_increment16c8c_db`, and everything that needs a Unix socket. No load or timing measurement was made.

**To run outside the sandbox:**

- `test_replica.ReplicaMirrorCases.test_BK6_healthy_replica_with_no_archives_has_no_L0_warning`
- `test_increment16c8e_db.RemoteProtectionConsumers` (it uses an rclone configuration), with mutant `c16c8f_r3_bk6_l0_drops_warning`
- `test_increment16c6c_db.RoundTwoProcesses.test_BK6_W28_local_and_declared_copy_status_and_warning_match_L0`
- `test_increment16c8b_db.ArchiveCases.test_BK6_archive_status_and_hub_agree_for_old_verified_and_failed_latest`
- `test_increment16c8c_db` in full, for the long cases
- `test_increment16c8a_db.RetiredNamesMirror.test_S6_offsite_authenticated_log_excludes_names_from_purged_frame`, the one error above

## Questions for the text

1. After a change of the projection version, may pages be partial more often for up to seven days, or must the upgrade project the events again?
2. D4 does not say what a page does when a key is withdrawn while it is built. I let it begin again. Is that the wanted reading of §15?

## Record

- **Findings.** The six of the review, confirmed; the purge fault; position 0 (now W-65); my own error, repaired. No other.
- **Realized results.** Only software test results on made-up data, with set clocks and expiries. Not examined: owner data, a real key service, a real upgrade, load, the full suite.
- **Variants.** One product design was built for each finding. The one for F-B32-01 was changed after W-65 and again after T-56 failed, and the key check moved under the cache's lock after I read it again. Several tests were corrected after I saw them fail. Considered and not built: the version bound into the encryption, a stand-in committer, and passing the count through each signature. There were no held-out data.
- **Tensions with D1 and D2.** I searched the local workplans, the history and the merged branch for F-W26-01, F-B21-02, F-B24-01, F-B28 and F-B32. Found open: F-W26-01 (from Claude; is the status `deleted` a deletion marker under D1 §11?), with the owner of D1's text; F-B21-02 (from Sol), until the code of vote 1; F-B28-01 and -02, under core question 5 (D-223). None is decided or closed here. Not reached: issues on GitHub, private talks with the owner, the full history of all branches. This piece needs no change of D1 or D2.

## Changed files

| File | SHA-256 |
|---|---|
| `src/upms/README.md` | `593c2271fb673cbfbcc2583c759ab12742ff05313e9ab75decf85a1fba8e562c` |
| `src/upms/checkpoint.py` | `f15d153ffe8b5348c9a730316e30dd2c1bdfff8c369c26577ed3e05de870ad19` |
| `src/upms/committer.py` | `eb5b8dd91124641f091f4d11cc9cf5350bae63bfa5cd258e6ffb3d525dff459a` |
| `src/upms/coordination.py` | `6cdab1986e8a8f5d9fa1295dbcacfec0f6ecbe5929ec853850c8f5062abb1310` |
| `src/upms/crypto.py` | `8c47a252a335214d475f23a69203a368cbff57baa15412498b1ff86b7f171ee2` |
| `src/upms/hub_storage.py` | `91b5fe14314ed3c5f9caac2b2d0d0fd5c355a232bf4d22e526886a7c365200e7` |
| `src/upms/lexical.py` | `e20633a139241b3441093ebc4bc1a678d147096b94d0a9c240ad4216bd451254` |
| `src/upms/overview.py` | `fc460317a2eb34d1a553158b2581c3a61b8d9ee9b0f442e4796202d080c554e4` |
| `src/upms/purge.py` | `f006cf619f7c4a834b00851460d34c1feeaedc86dd948af98a5660903600e639` |
| `src/upms/reads.py` | `49e96c47a983b93619c45ca26ca5b91b9ba0753a88b321cfafdb3529487e815c` |
| `tests/README.md` | `66f594483c7973bfc68d1fb623e29beebcdf550edd5b0e156761eacc7124136b` |
| `tests/review_mutants.py` | `93b264954f0115f1172accd2bf9b8bf47de167e911f48574a80022c6336e28a0` |
| `tests/test_committer.py` | `673bcf3192a94d5b03e4b80be6cbc712632abfa6095e6bdd9b869c60372bfede` |
| `tests/test_increment16c6a_db.py` | `9efc556ae8dc6bc01dbb55ec34c025a6070018aedfb91e412132c83213086bf4` |
| `tests/test_increment16c8c_db.py` | `789212b2888347b3eadb8ddca6282fc5fb93e112dd6f24b657d5781bca00bf6c` |
| `tests/test_overview.py` | `3d8925f03e7d507030678feee084444ed618e263d4445633456977d1b83c5a2b` |

