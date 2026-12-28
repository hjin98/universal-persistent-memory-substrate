# UPMS Increment 16c Boost P49T

26 December 2026 · SSDP 7.2.1 (no task names another version) · D4 implementation, for independent review

**What this is.** Four musts of Codex's review B54 (`UPMS_Increment_16c_Boost_T145U_P49S_Sol_Review_2026-12-26.md`, F-B54-04 to -07). Authority: D4 0.85 with Amendment 16 (D-228), D4 §§10.10, 11.1, 11.3, 13.1 and 20, readings R-36, R-40 and R-41. Base: F104.

**Result.** -06 and -07 are repaired, and -04 for every page that has its hits. The second search of P49S is taken out (-05). One case is left out, because D4 §10.10 cannot be met there without a second search; see "Open". The product changes by +77 and −72 lines, net +5. The aim was no growth. The five lines go to the count at release and to the page with a hit alone. No schema migration, no contract change. An independent review is still due.

## What was wrong and what changed

| Finding | What was wrong | Now |
| --- | --- | --- |
| -04 | The first page of a context was measured with a hub row, although a page with one hit alone can be lawful and much smaller (605 against 1,218 in the test's fixture). | The smaller of the two counts. If a checkpoint or the start of the changes must lead, only the page with that row counts. |
| -05 | P49S priced the restart of a context with a second search: a second snapshot, work outside the budget, a wrong price. | Taken out. A walk reads one snapshot and runs no search. The restart is measured in the packer, from the rows that the walk already has, inside the 200 ms. |
| -06 | A late refusal such as `hub_projection_changed` went out after the clock. A spent check cap after the clock counted as work. | A build has one way out. It asks the clock first. |
| -07 | If a cap ended the check at release, no number was raised. | The cut belongs to the build that it ends. Each build has one mark and counts once, there or at its end. |

**On the bare reply in -05.** Codex saw a count of 11 sources in a bare reply after a source had been withdrawn. This stays. D4 §13.1 gives a response without memory content "a size-only accounting entry … carrying no content", and no check of single items. The count is that of the build's own snapshot.

## Every exit, and what decides it

`get` in `overview.py`. All steps of a build either give a result or end in one stored failure. Then one place decides:

| Exit | Decided by | Counted |
| --- | --- | --- |
| 1. The page | A row fits, and the clock has not run out | As work if the commit cap cut the view |
| 2. The notice alone, or the bare reply, with the recovery | Nothing fits, and the clock has not run out | As in 1 |
| 3. `position_unsatisfied` with its reason (view changed, token, or `incomplete` for a view that the commit cap cut) | The projection refused, and the clock has not run out | As in 1 |
| 4. `incomplete` for a later page | The clock has run out, whatever 1 to 3 had found; or the check cap is spent | Time if the clock has run out, else work |
| 5. The short cut reply for a first page, or its bare form | As 4 | As 4 |
| 6. A refusal of a right, of an absent record, or of a service that failed | The refusal itself, at any time | No. No cap ended this build |

Three things pass this place by, as before. Unreadable restore coverage gives `coverage_unavailable`. A withdrawn key starts a new build. A database error is an error. None is counted.

After the build, the check at release has three ends:

| Exit | Decided by | Counted |
| --- | --- | --- |
| 7. The page goes out | No later commit matters | Nothing more |
| 8. A new build, or `release_unavailable` at the last try | A later commit matters, a right is gone, or the safety check itself is late | No |
| 9. The same | The clock or the check cap ends the search for later commits | Once, if this build has not counted yet |

A change against P49S: a build that the commit cap had cut and that then meets a refusal of kind 6 is no longer counted.

## Open: what a walk of a context costs to restart

D4 §10.10 says: "Where the remaining task allowance … cannot hold the operation's smallest first page …, or, on a later page, the smallest page that starts at the row the page stopped at, the one call is the owner's escalation". R-40 makes the recovery a restart at the first page.

The first page of a context holds the outcome of a search: its hits, or at least the statement of what was searched. A walk through one line's sources has no search. So the size of that page is not known there. To know it, the walk would need a second search, up to 1 s of engine time and its ordering and rendering, for a reply that shows nothing. I did not build that.

**What the code does.** It measures what is certain without a search: the row that must lead, or, without one, what stands beside a hit. If the balance cannot hold even that, the owner's escalation is right. If the balance lies between this size and the real one, the restart is offered although it does not fit. The restart then says so itself and offers the escalation ("A follow-up that still does not fit answers with its own recovery", §10.10). The cost is one more call and one notice page. If the escalation is offered, its estimate can be too low by the hits.

The same holds for an ordinary later page of a context in a later window of hits, because the first window is gone there too.

**For the lead to route.** This may be a SERIOUS CHALLENGE to §10.10 for `get_context`: the sentence asks for a size that the operation cannot know at that point within its budget. A sentence such as "where the first page's search part is not known, the part known without a search is judged" would settle it.

## Weak points

1. The operations here use no margin of R-36, because §10.10 asks for one only "where the operation's recovery uses one". Token sizes vary, so an offer at the exact edge can still miss.
2. A first hit that is too large for any page is measured in its shortened form only if the page stands at it. The page with a row then counts instead.
3. The stored failure keeps the build's local data alive until the reply is handed over.

## What is checked

New or changed in `tests/test_hidden_changes.py`:

- `PackedSizes` (new, no database): tokens and identities of one length. The two sizes of a recovery are compared with the smallest page that the packer really gives, over the bounds in steps of 4. Contexts with and without a leading row, with 0, 1 and 3 hits; walks with 1 to 19 sources left; a walk of a context and a later window never overstate.
- `CutAtRelease` (new): six ends of the check at release and what they count.
- `test_W75_the_clock_goes_before_a_refusal_that_rests_on_the_projection` (new): source walks and later pages, in time and late; two refusals are put in by the test. A refused right stands.
- `test_W75_the_owner_misses_no_cut_build_whichever_way_it_leaves`: one case more, the last check spent after the clock.
- `test_W77_a_walk_recovers_by_what_the_restart_and_the_pending_source_cost`: the balances now stand 100 or more tokens from each edge, and no search runs in a walk. The case of a context between the two sizes is left out, as stated above.

**The test that failed once in the lead's run.** Its last part looked for the bound at which one of three sources fits. The last three sources without a token are about as large as one with a token, so the random size of a token could decide. That part is now in `PackedSizes`, where all tokens have one length.

My next version was still too close to an edge: it failed once in 15 runs. In 1,200 calls of a probe, one notice page did not fit into the 30 tokens of room that the test gave it. So the whole class `SourceRecovery` now counts each opaque token and each identity alike. The probe then gave the same sizes in four rounds and no odd result in 1,200 calls. **The final version passed 12 of 12 runs**, at a load of 15 to 19, and once more in the whole module.

**On the unchanged code of F104** the new tests fail for -04, -06 and -07, and the walk of a context runs its second search. In `PackedSizes` the tests of a walk fail there for another reason too: F104 measured the restart outside the packer.

## Mutants

10 new ones, `p49t_`; each fails at an intended assertion. 14 older ones and 7 of P49S had lost their place and are repaired. `p49s_restart_without_its_hits` is gone with the code that it changed. All 20 that remain of these fail when run. `p49s_pending_source_with_a_token` first survived the new unit test, because the test's token was too short; the test is repaired and now catches it. Anchor check: 3,675 definitions, 0 invalid.

## Runs

| Module | Result |
| --- | --- |
| `test_hidden_changes`, final version | 32, all pass |
| `test_overview` | 94, all pass |
| `test_increment11c_db` | 40, all pass |
| `test_coordination` | 23, all pass |
| `test_increment11e_repair_db`, `repair2` | 19 and 11, all pass |
| `test_increment11e_repair3_db` | 6: 5 pass, 1 failed once, see below |
| `test_increment16c6a_db` | 84, all pass |
| `test_increment16c8c_db`, `ContextShares` and `AccountingCases` | 15: 14 pass, 1 failed, see below |
| `test_contained_restore_db.ArchiveRoundTrip` | 1, passes |

**Two failures, checked against F104 in turn, with the number of rounds fixed beforehand.**

- `test_X21_native_overflow_drops_reused_hub_lines_and_the_continuation_resumes_them` looks for a page that overflows by the random size of its tokens, and sometimes finds none. Six runs each: 2 failures with this piece, 2 on F104. So it fails at random without this piece too. Six runs cannot exclude a small difference.
- `test_R3_01_long_hit_is_shortened_on_the_checkpoint_page` had no hit once, at a load of about 25. Eight runs each: no failure in either tree. 300 calls each on one store: always one hit, 1,380 to 1,402 tokens here and 1,381 to 1,401 on F104, far from the limit of 1,500. If the search's time is cut to 4 ms, both trees give this same picture. So a search that ran out of its 1 s is the likely cause. I did not prove it.

For a short time three test processes ran at once, one more than allowed.

**Not run:** the whole suite, the other classes of `test_increment16c8c_db` and `test_contained_restore_db`, `test_large_capture_db` (its product files are unchanged), and anything that needs Unix sockets. The piece adds no test that needs one.

## Questions of the common rules

- **Material findings:** the open case above, and the X21 test that fails at random. None other.
- **Realized results:** the runs and mutants above. No statistical claim is made.
- **Variants:** three for the price of a restart. A second search: refused by the review and the brief. No price for a context: a balance that is certainly too small would still get a restart. The part that needs no search: chosen, because it is never too high, runs at the walk's own cut and needs no special case. One design for the way out.
- **D1 and D2:** the piece relies on neither. I made no search for recorded tensions.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/overview.py` | `ebf9d053a2dfb3c1c5d1bd9579e7ddc7be883d2652659b5389c3e3ca7d5cb0a9` |
| `src/upms/README.md` | `7d3feee6f9e20a0979f0500a372816a740ac09ea68fc7752bb7ad2fc6cff74dd` |
| `tests/test_hidden_changes.py` | `323cf4ebecc63aae12d8b8a92383ca539d0d543050b3e9ad3096c40da2af91ce` |
| `tests/review_mutants.py` | `2d06ed16ee22ac2607bba19cf7fb39a31be57f2b64699db4b154f617dc158472` |
| `tests/README.md` | `44638da17f92c898114a5d2cb775235e75637a45db190cf7a9bec67b2f07c13a` |
