# P108: review by Claude (Opus 5.6)

28 December 2026 · SSDP 7.2.1 · Amendment 8 draft 3 (D-250), points 1, 2 and 5 · Codex built it; I did not.

**NO-PASS, for one gap in the T145 test.** The program is right on all three points. The repair is ten test lines.

## Findings

**F-RP108-01 · must · T145 accepts a program that trusts a split or stale run.**
Evidence §4.3, T145 (Amendment 8): "trust a stale, split or gap-crossing run". D4 §9.1: signs count only for "the same complete ordered run".
In `BordersOfARun` the correction always falls on span 0. The program looks for the signs in the segment of the run's first span. That segment then has none, so the border stays open even if nobody checks the other spans.
*Seen:* I removed the condition `all(owners.get(s.ref) == part for s in run)` in `index.py`. The whole module `test_t145_db` passed. It also passed when only split runs, or only stale runs, were trusted. The planted fault `p107_an_earlier_generation_counts` hides this, because it also starts from the last span.
W-110 (`test_p97`) does catch the removed condition and the stale variant; T145 does not.
*Repair, not applied:* `scratch/rp108-probes/repair-F-RP108-01.diff` (+10/−6, tests only). It adds a split and a stale run whose last span is corrected. With it the unchanged program passes the module, and all four variants fail at "the product". The fault `p97_border_accepts_a_split_run` is this very change: name the T145 test there too.

**F-RP108-02 · limit · The record of part (a) names an earlier test file.** It binds test `25cd8064`; the final one is `00e41986`. Run (a) and (c) on the merged state before T145 is closed.

**F-RP108-03 · wish · Two loose checks.** The lexical loop of `BordersOfARun` drops spans that are undecided for another reason; the seeded sequence does compare them. W-129's withdrawn continuation accepts any error; name the expected one.

## Answers

1. **T145.** Apart from F-RP108-01 the reference is independent. Texts come from the fixture ledger, spans from canonical rows checked against it, signs and identifiers from the separate matcher, runs from the logged publications. Reason and notice are written out in the test. Equality is asked for every plan, at both cuts, for the original, rendering and structural routes, with the reason, the count and the notice. Part (c) requires an open span at each cut. The named cases exist and assert something.
2. **Restore warnings.** The three grouped sentences are those of D4 §14.4. Ten single forms are byte for byte as before. "Latest" follows commit order; the bounds are right. All callers use the one helper; only `upms status` lists singly. The restore code cannot write a missing start; old and new code would both stop with an error on one. Replacing the test of a full page is right: at most three lines remain, and `test_increment11c_db` still checks the refusal for an overview page.
3. **W-129.** By reading and by the builder's log: limits, totals, effects, frame, the 80,000-name walk and the withdrawal are checked as the row asks.
4. **Older tests and faults.** Each change follows from D4 §14.4 or evidence T145.

## What I ran

Variants: 26 planted faults, chosen from the brief's list and from the conditions in the code, and one repaired test.

| Kind | Faults | Result |
| --- | --- | --- |
| T145: too much, too little, reason, notice, sign, identity, gap, word as name | 16 | all caught |
| T145: split or stale run trusted | 4 | 3 accepted, 1 caught (starts from the last span) |
| Restore warnings | 4 | all caught |
| Scheduled totals | 2 | both caught, one only by the small test |

**Examined:** the change, the sentences, the border code, the stored records and logs. **Not examined:** the large walk and (a) and (c) run again, whole modules `test_p92` and `test_p96`, the full suite, Unix sockets, the three protected reference files, other seeds.

No judgment rests on D1 or D2 alone; I searched only Amendments 6, 7 and 8 for tensions and found none.
