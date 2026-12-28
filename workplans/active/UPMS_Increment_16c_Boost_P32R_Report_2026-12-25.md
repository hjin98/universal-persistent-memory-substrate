# Increment 16c, piece P32R: checkpoint and overview, second round

Date: 25 December 2026. SSDP 7.2.1. Implementer: Claude (Opus 5.6). Not independently reviewed yet.
Source: `UPMS_Increment_16c_Boost_P32_P36_Sol_Review_2026-12-25.md`, findings F-B24-01 to F-B24-06, and two failures that the coordinator sent during the work. In force: D4 0.85 and evidence 1.89 with Amendments 1 to 6, 8, 9 (draft 5) and 10 (draft 3).

## Result

| Finding | Outcome |
|---|---|
| F-B24-01, time | Repaired. `as_of` no longer comes from the last commit. |
| F-B24-01, stale mark | Repaired for hidden checkpoints. Other hidden records still count (question 3). |
| F-B24-02 | Stays a limit. One README sentence (I-116). |
| F-B24-03 | Repaired. The warning is a fixed part of each answer with content. |
| F-B24-04 | Repaired in the index form and in the text. |
| F-B24-05 | Repaired. An expanded coordination record leads to all its sources. |
| F-B24-06, the walk | Repaired. A cut walk says `scan_deadline`, and the same call goes on at the same source. |
| F-B24-06, key custody | **Not repaired.** The brief names only the walk. See "Left open". |
| BK-6, backup line in a cut answer | A real gap, repaired. |
| T46, one line more before the projection | The edge of a page, not a difference. The test now compares all pages. |

## F-B24-01: the time and the stale mark

**The fault, shown.** On the old code a hidden checkpoint was saved between the read's own right and its snapshot. The lines were equal and `as_of` was later. With the commit limit set to 2, one hidden checkpoint turned a whole answer into a stale one. A stale answer had the time of the hidden checkpoint if the projection had ended there.

**What the texts ask.** D4 §11.3 names no time. Core §10.5.1 asks for an "as-of" and does not define it. So no text asks for the time of the last commit of any kind.

**The time now.** `as_of` says until when the answer holds everything that this reader may see.

- A current answer has the start of the read. Commits run one after the other, and the read's own right is one of them. So every commit dated before the start is in the snapshot. This assumes that the program and the database share one clock, as they do on one host.
- A stale answer has the time of the newest change that the reader sees in it, or else that of the checkpoint it starts from.
- An answer cut before its snapshot has `null`, as before. A stale answer whose deadline also ends has `null` now; it had a time.

**The stale mark.** §11.3 speaks of "every commit" and 1,000 commits. Amendment 10 says of a hidden or suppressed checkpoint that it "changes nothing in the answer". I followed the later and narrower sentence. If the count is over the limit, one more query finds the checkpoints in the gap, and those that the reader may not see are taken off. A checkpoint that the reader sees still counts.

**What stays.** A hidden record still costs time, and the 200 ms can end sooner through it. Core §14 calls timing an open residual and claims no constant time.

## F-B24-03 and the BK-6 failure: fixed warnings

- The checkpoint warning was a line of the hub, so it stood on one page only. It is now the field `checkpoint_notice` and one line of text, on each page, on each page of sources and in the early partial answer. It is charged there. The owner does not get it. `total` is one lower for a session.
- D4 §14.5 says that L0 carries the backup line while a warning holds. The early partial answer lost it if the deadline came first. It is now read alone, in the same short separate snapshot that already read the restore gap. If that read fails, the answer is refused with `coverage_unavailable`, as it was for the restore gap.
- A test forces the deadline at three places, for the overview and for both forms of the context, for a session and the owner. It checks the restore gap, the backup line and the checkpoint warning in the data and in the text.
- **Weak point.** With an online replica, the backup state also asks the standby and reads the copy of the log. The separate snapshot does not limit those two steps. The ordinary path has the same property.
- `test_BK6_healthy_replica_with_no_archives_has_no_L0_warning` needs a Unix socket. **Please run it outside.**

## The room for the warning

The warning on each page costs about 13 tokens of data and 10 of text. The neighbour tests showed what that broke. `test_increment11e_repair3_db` asks that the first page of `get_context` holds the checkpoint and a hit within 1,500 tokens, and that the fixed structure stays within 500. With the warning the structure measured 504 to 505, and a long hit no longer fitted beside its checkpoint.

The old code was at this edge already: one case (`excerpt`, before the tier is built) failed in 2 of 2 runs there.

**Change.** `get_context` no longer sends `checkpoint_watermark` (about 65 tokens). No operation accepts this token, no product code reads it, and D4, the evidence and the amendments do not name it. The page names its start in clear: the checkpoint itself, or the line `overlay_start`. The same function already left out `watermark` and `release_record_ref` for the same reason. `get_overview` still sends the field.

**Now.** The test passed in 8 of 8 runs. The structure stands at about 465 at most. That count includes two lines of text that the check did not count before, the warning and "Earlier changes".

**This is a visible change of an answer, and it was not in the brief.** If a client outside this tree uses the field, it must come back, and then the page has no room for the warning in both forms. Please confirm it (question 6).

**A first try, taken back.** I first left out the second author, the microseconds of `as_of` and `level`. The neighbour tests showed that `level` is not constant in `get_context`, so my reason was false. The other two did not give enough room.

## F-B24-04: the index form

An event keeps time, precision and author. A checkpoint keeps its time. An unknown time is `null` in the data and `"time":null` in the text. The author of a checkpoint that is shown by its headings is still absent from the index form: that is F-P36-04, which is with the owner.

## F-B24-05 and F-B24-06: the walks

- `expand` of a coordination record uses the source walk of the hub. The answer is `cut`, names the next call, and that call has the record, the layer and a `continuation`. The token is bound to record, layer, task, recipient, session, scope and all sources. Each page judges them again.
- The daemon now looks at `revision` also when a `continuation` is given. Before, it ignored `revision` in that case. A caller that sends the token of one record with the `revision` of a coordination record is now refused.
- The reason `scan_deadline` is new. D4 §18 lists `position_unsatisfied` and no closed list of reasons.

## T46

The overlay and the projected history are the same query, so I looked for a difference and for the edge.

- On the old code, one unchanged store was read 20 times. The size of the same page varied from 1,345 to 1,389 tokens, because tokens are sealed with fresh random bytes. At one fixed limit in that range the page held 3, 4 or 5 lines.
- The whole walk before and after the projection was equal, with the `correction_applied` change in it, and in 14 further steps with other changes.

The failed run fits this: its longer list was the shorter one plus one last line. I did not have that run's `total`, so this is an explanation by reproduction, not a proof about that run.

## Tests

- New in `test_overview`: 9 cases with `p32r` in the name. On the old code 8 of them were run and 7 fail. The eighth, the time of a stale answer that has no later change, passes there. The ninth, on the cut answer, came last and was not run there. The two source walk cases fail there already at the warning, so their own rules are shown by the mutants.
- **A fault in the tests of P32.** Their class switched off the 200 ms with a decorator that does not reach subclasses. So W-44 and W-47 to W-50 ran against the real clock. It is now done in `setUp`.
- Changed: F-09 (`as_of` is no longer the time of the position), T46, the reader of the replay test (warning on each page, unknown time in the text), and the readers of the X21 tests (one more fixed line).
- The tests that read the start of `get_context` from its token (COORD-1, F-07, W-47, W-48) now take the position from the program itself. For the overview, both are compared.
- The filler of the sizing self-test is larger by the 65 tokens that left the page.

## Runs

Loaded host (load 14 to 24), at most two test processes, `nice -n 19`, small synthetic stores. The final runs used the source and tests listed below.

| Module | Cases | Result |
|---|---:|---|
| `test_overview`, `test_overview_replay_db` | 69 | pass |
| `test_increment16c8d_db`; `test_increment16c6a_db` (T56 with 1,000 commits) | 29; 78 | pass |
| `test_increment11e_db`, `_repair_db`, `_repair2_db`, `_repair3_db` | 17, 19, 11, 5 | pass |
| `test_increment16c8c_db.ContextShares`; `test_increment16c8e_db` | 7; 20 | pass, with skips in the second for Unix sockets |
| `test_coordination`, `test_increment11c_db`, `test_session_capture`, `test_lifecycle` | 20, 40, 39, 24 | pass |
| `test_increment16c7_db`, `test_archive_ops`, `test_deletion` | 14, 36, 51 | pass |
| `test_increment16c6c_db` | 85 | 60 pass, 23 skipped, **2 errors**: the sandbox forbids their Unix socket |
| `test_contained_restore_db.ArchiveRoundTrip` | 1 | **failed once**, passed in 4 other runs, 2 of them on earlier forms of this piece |

**Two unstable tests.**

- *The archive round trip* failed with "a page holds no line". Size is not the likely cause: the page that holds the marked line alone had hundreds of tokens to spare in the measured runs. The test repeats a cut read up to 40 times on one task allowance, and the failed run took 57 s instead of about 35 s. I think the repeats used up the allowance, but I did not prove it.
- *`test_checkpoint_expand_continues_the_projected_document`* reads 24 to 27 pages against an allowance that ends at about 26. In 12 runs each side by side, 1 of 11 finished runs failed on the old code and 2 of 11 on the new. Before that, 4 of 4 failed on the new code and 0 of 4 on the old. The pages have the same fields and the same lengths on both, and the code that builds them is unchanged. I read it as chance of the random ids. The counts alone do not prove that.

**Mutants.** 20 new ones with `p32r_`; each makes its named test fail. 16 ran before the last changes of the page's form and were not run again. The re-anchored older ones fail too, except `c16c8f_r3_bk6_l0_drops_warning`: its test is skipped without Unix sockets. Some older ones fail with an error of the test and not at an assertion, as before (`c14b_…`, `c16a_r1_…`, `c11e_continuation_not_offered`). Anchor check: 2,866 definitions, 0 invalid.

**To run outside the sandbox:** `test_replica` (BK-6), the skipped cases of `test_increment16c8e_db` with that mutant, and `RoundTwoMirror` of `test_increment16c6c_db`.

## Left open

- **Key custody in the hub (second part of F-B24-06, F-B19-02).** The hub key stays in a local dictionary across later rights queries, and `hub_storage.read_event` also fills the shared key cache. Only the file read drops the local copy. §9.6 should not be called closed. `hub_storage.py` and `checkpoint.py` are unchanged.
- F-B24-02, as above.

## Questions for the text

1. **P32 reading 1: which scopes give the starting checkpoint of an L1 page of one scope?** Either only the scope shown, as now, or all that the reader can read. I recommend the scope shown: it can list more, never less.
2. **P32 reading 2: what does `get_context` without a task lead with?** Either the latest checkpoint of the task that the reader saved last, with its objective as the search, as now, or no checkpoint at all, like the overview. I recommend the first, with one sentence that a closed checkpoint does not lead.
3. **Do other hidden records count toward the 1,000 commits?** Either every commit counts, as §11.3 reads and as now, or only those that the reader may see. I recommend the second: D1 F-46.2 says that hidden records are never counted. It needs a rule for the work, because each commit of the gap must then be judged.
4. **Is the warning given once in each answer?** §11.1 says "gets once". Built: once in each answer with content, as the review reads it. I recommend that §11.1 says so.
5. **Shall D4 define `as_of`?** I recommend: "`as_of` is a time up to which the answer holds every commit that the reader may see; it never depends on a commit that the reader may not see."
6. **May `get_context` leave out `checkpoint_watermark`?** Either it stays out, as built, or it comes back and the warning stands only once per page there, in the data or in the text. I recommend that it stays out.

## The four answers

1. **Material findings, also from tools.** The missing backup line in the cut answer; the page that was too full for the warning, and was at its edge before; P32's tests on the real clock; the two unstable tests; key custody still open.
2. **Realized results.** Yes: test runs, mutants and token counts, on synthetic records only. Null envelope: no real store, no quiet host, no several people at once, no full suite, no Unix-socket test, no measurement of time.
3. **Variants.** One form of each repair is kept. Changed after seeing results, at least: the query for hidden commits (2 forms); the room for the warning (4 forms: none, two savings, three savings, one token left out); a finer ladder of locators in the cut answer (tried, dropped as not needed); and at least 9 corrections of fixtures or tests. The texts and the accepted tests decided. The room was chosen by numbers, on the same fixture that then confirmed it; there are no held-out data.
4. **Recorded tensions against D1 and D2.** Searched: D1 1.22 (F-46.2, F-46.3, F-49, F-53), the acceptance map W22, the reviews of Amendments 8, 9 and 10, and the ratification records. Found, as recorded: SC-16C8C-01 with F-080-01 (F-46.3, settled by D-209); F-A4-14 and F-A4-21 (F-46.2, D-214); P14's challenge on hidden records in the deletion preview (F-46.2), answered in code by P24; SC-D205-R3-01 (D-207, D-208). Open there: F-D122-01, F-D207-R3-01, F-W26-01, F-FS7-04. Not reached: GitHub issues, private decisions, the history of other branches. No new conflict found; question 3 touches F-46.2.

No other agent was used. Same-family review of this piece would not be independent.

## Changed files

| File | SHA-256 |
|---|---|
| `src/upms/overview.py` | `fd40459cd03389b7e94ea04490ea165cff3e5a8d6ded4604a1f8c0cac7501225` |
| `src/upms/daemon.py` | `4454e2a309bf67b40650dd552674fbb87bf4420a31f9864c19d5539ed064dddd` |
| `src/upms/README.md` | `c5ddb6644ab1d02232e5f8fac1571ad727db882ef21b95c54db6e9758165c0df` |
| `tests/test_overview.py` | `898e55adf9417d1388f3c5e8f18f31d01aa3cd667eaf285e534bb90e5b6c80b0` |
| `tests/test_overview_replay_db.py` | `205cb951a3d22eaa64968c74f2caf73f7943b381453635bc492a2dee0e979eaa` |
| `tests/test_increment11e_repair3_db.py` | `160a1e31a8629692d92057263ad20c4a905468cb816205501ccbb183b0d4511e` |
| `tests/test_increment16c8c_db.py` | `52fef477196f1a7ede6aa128a3945919e8bd08dd7ca15e7d7112d8b59c888ec9` |
| `tests/test_increment16c8d_db.py` | `1244ece6590fecc631a04f56b531aee1ab60ffe66ea708e6e651d28a799dab81` |
| `tests/review_mutants.py` | `4d0dad07131f96924f721f7f1cec22413b6a49f6be31b8af3afc11da0c89bb95` |
