# UPMS Increment 16c Boost P49S

26 December 2026 · SSDP 7.2.1 (no task names another version) · D4 implementation, for independent review

**What this is.** Four points of Codex's review B50 (`UPMS_Increment_16c_Boost_T145T_Walk_Tests_Sol_Review_2026-12-26.md`, F-B50-04 to -07). Authority: D4 0.85 with Amendment 16 (D-228), D4 §§8.2, 10.10, 11.1, 11.3 and 20. Base: F100, which has P49 and P49R.

**Result.** The first three findings are repaired. The fourth asked for two test cases; the product passes both. The code is +18 net product lines, README apart. No schema migration, no contract change, no serious challenge. An independent review is still due.

## What was wrong and what changed

| Finding | What was wrong | Now |
| --- | --- | --- |
| -04 | A walk of one line's sources with no room offers a restart at the first page. It was offered if the allowance held one *source*, a much smaller page. The task then could not pay for the restart. A source that no class can hold was also judged after the allowance. | The first page of the restart and the smallest page of the pending source are measured apart. The ordinary rule then judges the balance after the notice. The recovery still carries no token (R-40). |
| -05 | The clock was checked only after a fit. A late notice page or a late bare reply still went out. | The clock is checked after the final fit, whether a line fitted or not. A continuation gives `incomplete` and no page. A first page gives the short cut reply, as before. |
| -06 | The owner's number was raised at two exits. A cut build that ended without a fit or in a refusal was missed. | One place at the end of a build counts it, whichever way it leaves. Each build counts once. If the clock ends a build that the commit cap had cut, the time number counts it, because the clock ended it. |
| -07 | The test of the failing disk did not reach the two steps after another publisher took the staged file. | Two cases more, at a call and at a start. Each case now also proves that its fault was reached. |

The sentences for -04 (D4 §10.10): "Where the remaining task allowance … cannot hold the operation's smallest first page …, or, on a later page, the smallest page that starts at the row the page stopped at, the one call is the owner's escalation". For -05 (§11.3): "discard any late result, including a late final fit". For -06 (§20): "each build counts".

**How the restart is measured.** The packer runs once more at a bound of zero, from the first row, in the index layer that the offered call names. For `get_context` the restart also has a search part, which a walk does not have. So the search runs once in this case. It uses its ordinary time budget and is charged to the engine allowance like any other. It happens only when not even one source fits.

**The smallest pending page.** The last two sources in one page need no token, and that page can cost less than one source with a token (354 against 395 in one run). The smallest of the measured pages counts.

## Weak points

1. The search for the restart of a context reads a newer snapshot than the walk. A change between the two can move the estimate. The page itself is checked at release as before.
2. That search costs time and engine allowance for a page that shows no source. The alternative was to leave the search part out. The estimate is then too low, and the restart is offered where it cannot be paid. A mutant shows this.
3. The measured size of the restart can differ from the real one by some tokens, because token sizes vary at random (R-36). At the exact edge the offer can still miss by that much.
4. F-GP49-02 is not touched, as the brief says.

## What is checked

New in `tests/test_hidden_changes.py`:

- `test_W77_a_walk_recovers_by_what_the_restart_and_the_pending_source_cost`: overview, context and `expand`. Four balances (neither, the source only, almost the restart, both), and a class that cannot hold the source. In the last balance the offered call is made and gives lines. The expected sizes come from asking for the pages themselves, not from the packer.
- `test_W75_a_late_final_fit_is_discarded_where_nothing_fits`: source walks, later pages and first pages, each with and without room for the notice.
- `test_W75_the_owner_misses_no_cut_build_whichever_way_it_leaves`: a page, no content, the notice alone, a refusal, and a time cut after a commit cut.

On a copy of F100's code the three tests fail: 21 failures and 3 errors over their cases. The errors are the missing `page_over_limits` field. The two disk cases pass on the unchanged product.

## Mutants

11 new ones, `p49s_`: 8 for the overview, 3 for the disk. Each fails at an intended assertion. 11 older ones had lost their place in the text and are repaired; run again, each fails at an assertion.

**A finding on my own P49.** Two older mutants (`p32_no_notice_without_a_task`, `p32r_notice_not_on_a_source_page`) removed the notice under the name that it had before P49. They changed nothing any more, so they could not fail. The anchor check does not see this. Both now use the present name and fail as intended. I did not search for other mutants of this kind.

## Runs

| Module | Result |
| --- | --- |
| `test_hidden_changes` | 27, all pass |
| `test_overview` | 94: 91 pass; 3 failed while less than 13.74 GB of disk was free. One names `disk_reserve`; the other two got no result from a write. Their two classes ran again with enough disk: 4 tests, all pass. |
| `test_increment11c_db` | 40, all pass |
| `test_coordination` | 23, all pass |
| `test_increment11e_repair_db`, `repair2`, `repair3` | 19, 11 and 6, all pass |
| `test_increment16c6a_db` | 84, all pass |
| `test_increment16c8c_db`, `ContextShares` and `AccountingCases` | 15, all pass |
| `test_contained_restore_db.ArchiveRoundTrip` | 1, passes |
| `test_large_capture_db`, `LargeDeferred` and `LargeCaptures`, texts of 1 MiB | 30, all pass |

Two of the mutants also met the low disk and stopped at an error that proved nothing. They ran again; the results above are from the later runs. A run of the whole `test_increment16c8c_db` was stopped by me at its start, because its two classes for this piece had just passed.

**Not run:** the whole suite, the other classes of `test_increment16c8c_db`, `test_contained_restore_db` and `test_large_capture_db`, texts of 10 MiB, and anything that needs Unix sockets (`test_large_capture_db.Processes`, for example). The piece adds no test that needs one.

## Questions of the common rules

- **Material findings:** the two mutants that could not fail, above. None other.
- **Realized results:** the runs and mutants above. No statistical claim is made.
- **Variants:** two for -04. The first left the search part out of the restart of a context. I dropped it, because the estimate was then too low. For -05 and -06 one design each.
- **D1 and D2:** the piece relies on neither. I made no search for recorded tensions.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/overview.py` | `52445179753477f6e4540609026070678448ae0fa520a97544896d33be1b5e9f` |
| `src/upms/README.md` | `df24f0623c91e76c9182a871e5132b7a5e8265793d4502c81d6cc2c9b57676b7` |
| `tests/test_hidden_changes.py` | `633964e69aca22994aeb6e1dfdc897c7857a788673087f6bf68b6d581b9c10f5` |
| `tests/test_large_capture_db.py` | `4a8c627a00b9f59f503e3b16dc63665afe057d7d0da2c1918152d085337cf18b` |
| `tests/review_mutants.py` | `9534e049c52316eaf4a5bab98dc64a8c67757dc2df7e4da0a2f410368b6031da` |
| `tests/README.md` | `80fbe4dc89939192da83be526edec5921dc1e03fcb3562fd2e18ca2191e8abd8` |
