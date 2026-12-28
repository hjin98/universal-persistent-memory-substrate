# P14 · Deletion barrier · Claude review · 25 December 2026

SSDP 7.2.1. Reviewer: Claude (Opus 5.6). Author: Codex (GPT-6.2 Sol). Measured against D4 0.85 and evidence 1.89 with their amendments, D1 1.22 and core 6.34. This review accepts nothing for the owner.

## Verdict

**PASS for the change itself.** The new statement returns the same parts as the old one and is much faster. The new tests fail on the faults they name.

**Two inherited faults stay open in the product (01 and 02).** The report says they are open and waits for an owner ruling. I read the ratified texts as deciding both already, so they can be repaired now. A trial repair of a few changed lines passed. Increment 16c should not close with them open.

## Findings by weight

**F-RP14-01 · High, inherited, open · a deletion preview leaves out readable effects without a sign.**
- Place: `deletion.py`, `snapshot`: `displayed = derived[:rooms]` and `affected[:graph.NODES]`.
- What goes wrong: renderings the caller cannot read use up the 1,000 places. The person confirms a deletion without being told that a note of theirs cites the deleted text. The answer reads "bounded", as it always does, not "truncated".
- There is a second way, which neither the report nor its test names. The search for dependents starts from the first 1,000 units in order of identity. A named target that sorts after the hidden copies is then not searched at all. I named two targets, gave the first 998 hidden copies, later 1,000, and let a readable note cite the second. With 998 the product showed the two targets only, truncated false. With 1,000, a trial that counted only readable copies but kept the short start list still lost the note, also without a sign. So both places need the repair.
- Shortest repair, tried in a copy:
  - filter by `authz.readable` before cutting: `list(islice((u for u in derived if authz.readable(...)), rooms))`;
  - give `_descendants` all of `affected`, not its first 1,000;
  - leave the flag as it is. It then depends only on what the caller sees.
- Result of the trial: the author's expected failure becomes a success, my two-target case shows the note with 998 and with 1,000 copies, and the other T84, BULK-1 and T168 cases in `test_deletion` and one X5 deletion case in each of the 16b and 16c8b modules pass. Cost of the longer start list was not measured.

**F-RP14-02 · High, inherited, open (F-B5-01) · a deletion that empties a scope starts at once.**
- Place: `snapshot`, `if ref not in targets`.
- What goes wrong: one event and its rendering are all that is readable in a scope. Deleting the event destroys both, without the hour in which to cancel. I ran the skipped test: `serving_blocked` instead of `scheduled`.
- The text decides it. §12.6 sets two different measures in one sentence: "when it **names** more than 100 units (**initial default**), or when it **deletes** a whole scope". It also says a rendering of the target "is purged with it". What is purged is deleted, so the scope is deleted whole.
- Shortest repair, tried: test the population against `{u["ref"] for u in affected}`. Both halves of the skipped test pass, and so does the existing test of the readable population. Then remove the `skip`.

**F-RP14-03 · Low to medium, partly inherited · very large deletions still miss the 2 s target.**
- The report measured small target sets and does not say how the time grows with their number. My synthetic store: 100,000 records, 300 parts, one run per cell.

| Targets | Old, s | P14, s | Simpler form below, s |
| ---: | ---: | ---: | ---: |
| 1 | 5.4–5.5 | 0.01 | 0.04 |
| 100 | 5.4–5.6 | 0.09 | not run |
| 1,000 | 7.0–7.2 | 0.74–0.79 | 0.20–0.24 |
| 10,000 | 19.4–20.2 | 6.4–6.9 | 1.3–2.0 |

- In the 10,000 case about 5 of 7 s go to `edit_link_refs ?| refs`, which compares every rendering's links with every target in turn. §13.2 names 2 s for the acknowledgement, and this statement is only one part of it.
- Shortest repair: `EXISTS (SELECT 1 FROM jsonb_array_elements_text(edit_link_refs) l(ref) WHERE l.ref = ANY(refs))`, which PostgreSQL can answer from a hash table.

**F-RP14-04 · Low · the T84 test accepts an answer that the texts forbid.**
- It also passes when the note is missing and the flag says truncated. That flag would tell the caller that hidden copies exist. After the repair of 01, demand `[target, note]` and a false flag, and add the two-target case.
- `expectedFailure` also stays green when the fixture itself breaks, so it should not remain.

**F-RP14-05 · Low · the diff holds a part that is not the piece's.** It removes the diagnostics `WAITING` and `Counter` from `test_allocation_growth_db.py`. The report does not list that file. The merged tree rightly kept them. Do not apply that part.

## The two questions

**1. Does the new statement find every pair of part and scope?** Yes.

Ways in which a deleted text can stand in a published or building part, read from the builders of the three tiers:

| Way | Found by |
| --- | --- |
| The deleted revision itself, any tier | direct arm |
| A rendering of it, any tier | it is in the purge set, so direct; in A also by `of_revision` |
| A rendering that only links to it, in A | `edit_link_refs` |
| A declaration that names it, in E2 | `referent_ref` |
| A revision only partly placed in an A part | `continuation`, in the shared join |
| An old part without a list of spans | the position range, in the shared join |

- E1 parts of a rendering that only links to the target are not selected. The old statement did the same, and `serving.rendering_retired` also keeps such a rendering live.
- A part whose build is still running is not in the table. The barrier's epoch refuses its publication. P14 does not touch that.
- Statistics cannot change the result, only the plan. No arm, join or condition depends on them, and `OFFSET 0` only fixes the order of work.
- Check: 12 random stores, two tenants, three scopes, all tiers and states, missing span lists, continuations, duplicate and unknown targets. Some stores had no statistics, some had fresh ones and some had stale ones. I also forced seven sets of planner choices. All 1,008 comparisons with the old statement agreed (3,689 pairs).
- One limit: equality with the old statement shows no loss against it. That the old one was complete rests on my reading of the builders in the table.

**2. Is the silent omission already forbidden?** Yes. No sentence is missing for the repair, and I do not support this SERIOUS CHALLENGE.

- D4 §12.6: the preview "returns, limited to what the caller may read: the target revisions; their authored descendants". The only limit on the list is the right to read.
- D4 §16, graph and ancestry traversal, deletion discovery included: "a truncated traversal treats what it did not reach as affected for deletion and as excluded for lineage, **and says so**". Core §14.2: "truncation explicit".
- X5 demands: "coverage reports the truncation". T84 demands: "The preview lists descendants, coordination records citing the target and the fixed line, never a count".
- D1 F-46.1: "Every material limitation along any dimension is stated". F-46.3 lists truncation among the known losses.

This forbids the omission without a sign. The sign cannot be the way out when hidden copies caused the cut:
- D1 F-46.2: "Coverage speaks only of records the reader may know exist".
- Core §12.3: "so a preview discloses nothing about scopes the requester cannot read".

Both hold together only if hidden records do not use up places. The line "bounded. Unreached derivatives are treated as affected." does not meet "says so": it stands in every preview and does not say that this one was cut.

F-53 decides less. It asks that the exact set to be deleted is shown before confirmation. The omitted note is not deleted, so F-53 is not broken by its omission. Hidden copies that are deleted unseen are the "Stated limit" of §12.6 (D-205 B8).

If the owner wants a clearer text, one sentence in §16 would do: "In a deletion preview only entries the caller may read count toward the limit." It explains the texts and is not needed for the repair. The report's wider proposal would also change when the flag is set, which nothing requires.

## The brief's questions

1. **Repairs.** F-B5-02 is repaired at its cause for ordinary deletions, see 03 for very large ones. F-B5-03 is repaired: hidden tail, late survivor and part lookup are now tested. F-B5-01 and the hidden frontier are open, and the report says so.
2. **Nothing weakened.** Set, order, fence, epochs, log order and stored fields are unchanged. No old test demands less. The changed anchor of the old A mutant is equivalent.
3. **Tests.** Four registry mutants failed for the named reason: 12,080 fetches, a missing pair, a wrong delay, a missing A part. The limits count rows, not time, and use no date, so load does not matter. The part test covers no part without a span list, no retired part and no second tenant or scope. My random comparison covered those.
4. **Smallest change.** Almost. The three `bool_or` flags and the grouping can go. Use `UNION` rows of `(revision, tier)` and the one condition `tier IS NULL OR tier = s.tier`. With the link test of 03 this agreed on the same 1,008 comparisons.

## What I examined and what not

- I produced and reviewed synthetic PostgreSQL results only: the comparisons and times above, 16 cases of `test_deletion`, the C06 case and two X5 cases. Host load was about 14 to 20, one run per timing.
- Variants evaluated: 11. They are the merged product, the old statement, two rewrites of the statement (link test only, and the simpler form), four registry mutants, the combined trial repair, its half without the longer start list, and seven planner settings counted as one. The criterion was the same pairs or the named test; none was chosen for its time.
- First trial runs did not start, because my copy of the source broke a relative link. Repeated after correcting the copy.
- Not checked: the author's 1,144 test names, `--check-anchors`, the four red assertions the author attributes to other causes, a full hour of deletions, concurrency, restore, replica, real data, D2 1.18.
- Recorded tensions searched for in D1: the D1 1.22 review and ratification, the reading of F-46.3 (D-209) and the D-207 package. The reading covers unprocessed spans only and says it leaves F-46.1 and F-46.2 untouched. I found no recorded conflict on hidden records in previews. Decision records outside these files were not searched.

## SHA-256

- `P14.diff` `b2cb925d1f27a6f8e20ff8cb2704550087c5140e93f3d569a33e22da03f8ae8e`
- `UPMS_Increment_16c_Boost_P14_Report_2026-12-25.md` `5dfdcf3e0b9be2a755db2848d1c353973752df39d7f1c5091ae75d94999b4c23`
- `src/upms/deletion.py` `36cbab2b64829bdb1afd5712ea6b9ef052bc115037127ad06f8609647f8efe00` (as in the report)
- `tests/test_deletion.py` `ea644956ab5cb9c5a869790a0306001d7f3272fc5a70ae54b3bbbeeb6d45a4a0` (merged copy, differs from the report's)
- `tests/review_mutants.py` `e51a9d814c9264021e63376a198257a5d3c173b321e3ed27534a30bc413b6e89` (merged copy, differs from the report's)
