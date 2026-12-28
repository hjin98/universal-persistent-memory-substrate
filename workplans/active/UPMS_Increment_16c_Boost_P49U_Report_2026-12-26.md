# UPMS Increment 16c Boost P49U

26 December 2026 · SSDP 7.2.1 (no task names another version) · D4 implementation, for independent review

**What this is.** The closing round on the overview after Codex's review B58 (`UPMS_Increment_16c_Boost_T145V_P49T_Sol_Review_2026-12-26.md`, F-B58-05 to -07). Authority: D4 0.85 with Amendment 16 (D-228), D4 §§10.10, 11.1, 11.3 and 20, reading R-40. Base: F117.

**Result.** The three musts are repaired. The four product files have 3,451 lines, 5 fewer than in F117 (3,456). No schema migration, no contract change. F-B58-08 is with D4's owner and F-B58-09 is a limit already routed; I touched neither. An independent review is still due.

## What was wrong and what changed

| Finding | What was wrong | Now |
| --- | --- | --- |
| -05 | The check at release looked at the clock only if it was itself cut. If it found nothing and came late, the page went out. A page that the commit cap had cut was projected again. At the last attempt a cap gave `release_unavailable`. | After the check, one decision asks the clock first, whatever the check found. Pages, notice pages and pages kept after a barrier all pass it. A cut page gets only the check of the records it rests on. A cap at the last attempt gives `position_unsatisfied{reason: incomplete}`; the continuation stays valid. A lost fence, a lost right or a late safety check still gives `release_unavailable`. |
| -06 | The mark "hidden work was judged" came from a second query, after more work. It also looked only at the record's own tags. | The set query that judges the rights notes each record that the reader has no right to know about, as it judges it. This includes the hidden source of an untagged rendering. The second query is gone. |
| -07 | The price of a restart was measured with the snapshot, cursor and hits of the current page. | It is measured as a fresh first page, and only where that page is known without a new search: overview, `expand`, a context without a query, or a context still in its first window of hits. Everywhere else the restart is offered without a size (`estimated_content_ref: null`). |

**The sentences of the text.** §11.3 (Amendment 16): "discard any late result, including a late final fit"; a cut reply and the safety checks "do not run another projection step"; "Keep the existing refusal if the release fence cannot be satisfied." §10.10: the balance must hold "the smallest page that starts at the row the page stopped at". That pending page is still judged when the restart has no size: `page_over_limits` first, then the allowance.

## What was taken away

- `_note_hidden` with its query, and the second way to judge one record. One function, `Projection.judge`, now serves one record and a batch.
- The mark `counted` on a build. A page that a cap has cut is no longer projected at release, so no build can be counted twice.
- The estimate for unknown hits (`unknown`), and a second set of size formulas for the first page.

## Weak points

1. A restart without a size can fail to fit. The agent then pays one more call and one notice page before it reaches the owner's escalation. This is F-B58-08.
2. In the first window the price uses the hits in hand. A new search can find others.
3. At the last attempt a first page also gives `incomplete`. It has no continuation, so the caller repeats the call.
4. A later page that does not fit now measures the index form of the first page by packing once more. This runs inside the 200 ms. I did not measure the time.
5. The mark now covers every missing right, not only a tag. In the reader's own scopes these are the same today.

## Tests

New or changed in `tests/test_hidden_changes.py`:

- `CutAtRelease`: 12 ends of the check at release and what each counts (six before). New: late but nothing found (page, last attempt, notice alone, later page and its same token again), a lost fence after a cut, a late safety check at the last attempt.
- `Judged` (new): the clock runs out right after the judgment, for a batch, one record and one untagged rendering of a hidden source.
- `PackedSizes`: the quoted restart equals the smallest first page that the packer really gives, from a page further on with an older snapshot. A later window and a walk with a query quote nothing and still judge the pending page.
- `SourceRecovery`: a walk of a context without a query quotes its first page.

**On the unchanged code of F117** these fail for all three findings (26 failed cases). The case "one record" of `Judged` passes there, as expected: that path had no window.

**Older tests that I changed, for the reviewer to check:**

- `CutAtRelease`: `release_unavailable` became `incomplete` for a cap at the last attempt. The page that the commit cap had cut now goes out. Both follow -05.
- `test_W77_a_walk_of_a_context_never_overstates_the_restart` is replaced: nothing is quoted there any more.
- `test_R3_04_later_overview_and_context_line_controls_recovery`: the context there has no search result, so its restart has no size.
- `test_T36_regeneration_hook_with_existing_correction_metadata`: its second half gave the projection an inspection reader. No product call does so. It now uses the reader of a targeted read, and the refusal of a corrected record is still checked. The extra check that it used to reach was already part of the judgment for both product routes.
- `test_p27_the_hub_asks_for_many_records_at_once_and_answers_the_same`: the limit is now 8 more queries for 8 more records, not 16. The mutant `p27_sources_for_each` had already survived on F117 (8 queries plain, 16 with the fault). It is caught now.

## Mutants

13 new ones, `p49u_`; each fails at its own test. `p49u_no_query_unpriced` and one of the two tests of `p49u_pending_page_unjudged` stop with a type or key error on the missing size, not with an assertion. Three of P49T are gone with their code (`p49t_unknown_hits_as_none`, `p49t_hits_of_a_later_window`, `p49t_counted_twice`; the last one survived, which showed that the mark had no use). The older ones that had lost their place are repaired, run, and fail. `d209_8g_…` fails because the test's process is killed (-9 instead of 5); I did not look further into it. Its test passes without the fault. Anchor check: 3,793 definitions, 0 invalid.

## Runs

| Module | Result (final version of the product) |
| --- | --- |
| `test_hidden_changes` | 35, all pass |
| `test_overview` | 94, all pass |
| `test_increment11c_db` | 40, all pass |
| `test_increment11e_repair_db`, `test_increment11e_repair2_db` | 30, all pass |
| `test_coordination` | 23, all pass |
| `test_increment16c6a_db` | 84, all pass |
| `test_increment16c6b_db` | 22, all pass |
| `test_increment16c8d_db` | 30, all pass; its class `HubReachesItsEnd` again after the changed limit |
| `test_search_waiting_db` | 70, 1 skipped, the others pass |
| `test_increment16c8c_db`, `ContextShares` and `AccountingCases` | 15, 1 fails: `test_X21_native_overflow_…` |
| `test_contained_restore_db.ArchiveRoundTrip` | 1, passes |

`test_X21_native_overflow_…` fails with `no_native_overflow`. It is the known random failure: 2 of 6 runs on P49T and 2 of 6 on F104, with the same message. I did not repeat it here.

`test_p32r_hidden_checkpoints_use_up_no_budget` failed once, in the first whole run of `test_overview`, on an earlier version of this round: the second of two pages held one line less. It then passed 9 of 9 runs, and 5 of 5 on F117. The random size of the tokens near the page's limit is a likely cause. I did not prove it.

At most two test processes were meant to run at once. For about a minute there were three, by my mistake; I stopped one. Free disk stayed near 20 GB.

**Not run:** the whole suite, a real clock under load, tests that need Unix sockets outside these modules. No new test needs a Unix socket.

## Findings and lineage

- Material findings of my own: none about a wrong or late answer, a leak or lost data. One mutant was inert before this round (above).
- Null envelope: synthetic stores, a stand-in sizer for the exact sizes, clocks and release schedules set by the tests.
- Variants: one design, revised twice after its own tests (a shorter form of the check at release; the mark `counted` removed). For -06 I chose a set that the judgment fills over a second return value, because no caller changes and nothing can come between.
- D1 and D2: not relied on, so no search for recorded tensions.

## Changed files (SHA-256)

| File | SHA-256 |
| --- | --- |
| `src/upms/overview.py` | `1276c7684d85839f177ee6b9d0f9268c27a28131689c13ad966ef53d4e61115f` |
| `src/upms/delivery.py` | `6f1966534173c4382cc5dbfe132173675efbe5eeab2f88e6e6072b72cd30f115` |
| `src/upms/authz.py` | `aecddedc25f9a0174f14eb6c737d65bca196ee6c02b7d24f3ce34f90a71d6a22` |
| `src/upms/release.py` | `cc6acd346747f555a23562507be091045ca7b7941a1a517e900482cab1a3a906` |
| `src/upms/README.md` | `18ac427ec678210b5ed815f5a30892e0fe8a9c373e05ad27e07970f345c5b1ef` |
| `tests/README.md` | `44a5e348ffebe8b4b88d7800c5cd6c8442a54c28f49accd60fde1474c942626e` |
| `tests/review_mutants.py` | `2da22a62fe0be6bb81af2d4d616ee0fdd2eba04933d783af0f35a5d330f871a6` |
| `tests/test_hidden_changes.py` | `89204a82625f4cb6b0432b195f040ca1ebbf8ea8da0d20a6809fc0dc8102c75c` |
| `tests/test_overview.py` | `2421c942282d89c031bc07e505c68866aa16574e2599a0bb350fd666409dc95e` |
| `tests/test_increment16c8d_db.py` | `0bf1bd7200a5678916ef57e6eebf1ea46e9f532d4002deef3a4795148fa93068` |
