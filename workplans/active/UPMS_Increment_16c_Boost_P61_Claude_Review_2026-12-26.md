# UPMS increment 16c · P61 and P61b · Claude review

26 December 2026 · SSDP 7.2.1 · State F135 · Claude (Opus 5.6) reviews code by Codex (GPT). Not an acceptance.

**Verdict: NO-PASS**, for one must. Part A of Amendment 25 holds.

## Findings

**F-RP61-01 · must · A cap at release empties a fresh page.** `overview.py:718–721, 738–752`. `recheck` drops the page, and the next build stops at once without lines. One commit landed during a first page's release, and the clock ran out in the projection check. The page of 11 rows came back with 0 rows and `enumerated: 0`, for a visible and a hidden commit, on the first and the last attempt. The same cap inside the build keeps 8 rows.

- The rule: Amendment 25 B adds to W-75 "including release. Fail a dropped row that qualifies and fits." The rows had just passed the safety check.
- F126 also gave 0 rows here before the last attempt; the amendment is newer. Its §11.3 sentence says "may keep". If that means leave to drop, D4's owner has to say so, because W-75 says otherwise.
- `test_p61b_last_release_cut_returns_a_fresh_partial_page` creates a record but never asks for it.
- *See it:* `scratch/rp61-probes/rp61_rows.py`, copied into `tests/`.
- *Repair:* keep the lost view's lines, snapshot and epochs for the cut reply. If the safety check fails, drop them. `keep_rows.diff` does this (8 lines added, 4 removed): 8 rows come back, stale, and the 11 tests of `AtRelease`, `CutAtRelease`, `Refusals` and `Clock` pass. Unreviewed trial.

**F-RP61-02 · limit · Two registered mutants survive their named tests.**

- `p49u_no_query_unpriced`: `test_W77_a_walk_of_a_context_without_a_query_knows_its_first_page` now asks only for the repeat price. So Q3-9(q)'s "measured price without a query" is checked in the packer only. Repair: add an `excerpt` call at a small allowance and compare the restart price.
- `p49u_lost_fence_is_a_cut`: the first-page cut no longer carries a refusal that could leak. Repair: retire it or give it a witness.

**F-RP61-03 · limit · Two tool descriptions lost their sentence.** `mcp.py:69, 156, 159`. One now reads "data, not instructions. Repeat." D4 §19 asks them to state that retrieved content is data. X13 looks only for the fragment. Repair: use `_DATA` alone again; X13 with its 2,000-token bound passes.

**F-RP61-04 · limit, older · A first page can ask the owner in vain.** `delivery.py:171–178`. If the allowance is short and the smallest first page is over the class limit (a large checkpoint, 1,541 against 1,500), the offer is an escalation. After approval comes `page_over_limits`. §10.10 puts the allowance first here, so this is D4's.

## The questions

1. **Later pages: the offers end.** In 11,000 random walks over the packer and `recovery` none looped, no refused page would have fitted, and every later offer could be paid, also after the notice charge and with changed allowances. Only 61 offers were later restarts. Token sizes were fixed; real ones vary a little, so a price at the exact edge can fail once, and an escalation follows. By reading only: a changed hub ends an approved page with `position_unsatisfied`; a new price gets a new approval.
2. **Unknown price: right.** Every later page of a queried context gives `null`, with the restart still offered. First pages still quote the window just searched; Amendment 25 changes only later pages.
3. **Cut reply: bounded, stale, partial, no continuation.** It holds no row at all (F-RP61-01). A lost fence still gives `release_unavailable`.
4. **Hidden work: the count per build is right**, after a retry and for a kept page. `enumerated: 0` lets an onlooker guess at a commit during the release. Core Amendment 1 §5, as Amendment 25 cites it, allows that inference.
5. **Changed expectations:** each follows from Amendment 25 or from F-B61-03 and -12, apart from the loss in F-RP61-02. **The bilingual test is unsteady, not order-dependent.** Alone it failed 2 of 4 runs on F126 and 0 of 4 here. In both trees 12 equal calls on one store gave pages with and without a hit, at 1,460 to 1,500 of 1,500 tokens.
6. **Merge: nothing lost.** In P61's nine files, F135 is P61 plus the changes from F126 to F134, line for line. F126 has P49U's `overview.py`.
7. **Smaller form:** no, but the `mcp.py` change can go.

## Evidence

Realized fixture results that I produced, ran and read: 20 tests of `test_hidden_changes` passed; of 23 registry mutants that P61 changed or added, 21 were killed; the walks and probes above. Synthetic stores, injected clocks. Not run: whole modules, archive, restore, real timing. Variants: the 23 mutants, F126, the row repair, the description repair. Question 4 touches D1 F-46.2. I searched the W22 register (revision 2), Amendment 16 and the semantic history and found F-B28-01, -02 (D-228) and P14's challenge (P24), all answered. Nothing rests on D2.
