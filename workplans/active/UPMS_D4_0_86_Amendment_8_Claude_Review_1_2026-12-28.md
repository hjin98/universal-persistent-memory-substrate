# Amendment 8 of D4 0.86, draft 1: review 1

28 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6)

Draft `373cd46ef4afe4644a328cb2019e2a3e998a6a06d35f3dc02cdd3e7dc8e614ff`
Page `8e4b53bb0f4df93e7a4a765bae74d981eb4009236b920d664463f610efa640e7`

| Vote | Verdict |
| --- | --- |
| 1 | NO-PASS; PASS with 01 |
| 2 | NO-PASS; replace by 02 |
| 3 | PASS with 03 |
| 4 | PASS, no text |
| 5 | NO-PASS; replace by 04 |
| 6a, 6b | PASS: keep the rules |
| Page | NO-PASS; PASS with 05 |

`apply.py` works as stated: 195 earlier and 20 new anchors, each once.

## F-A8-01 · must · T145 (evidence, right owner)

"Definite results after rebuild" is false. A published sign that fits leaves its border possible (D4 §9.1) until reading is built. Probe of part (c), every record whole in one segment: 4 of 300 word, phrase and exclusion plans leave 12 spans undecided. The test as built requires undecided spans at both comparisons. The draft fails the right program. P107's sentence is right. Exact equality stops both too much and too little. The planted faults are good.

Oracle, first sentence (keep the old second; the draft lost "every plan"):
> At both comparisons, production and the reference agree on every plan, for each route, in the exact groups and on the exact set of undecided spans.

Agreement:
> At either comparison, a span that D4 §§9.1 and 10.2 leave undecided at a border is no failure if the reference leaves exactly the same spans undecided for that plan and route, and the product gives that reason and the border notice. The reference finds them by three-valued evaluation from the fixture's bytes, runs and gaps, the checked published membership and generations, its own signs and the kinds of atom, never from the product's result. Any other skipped exact-route input, any cut to exact execution or group assembly, and any other incomplete exact result fails.

Closure:
> Except as Agreement allows, every incomplete exact comparison fails. While borders are only marked, some plan of part (c) has undecided spans at each comparison. Separate border cases exercise fitting and excluding signs, stale and split runs, a redaction gap, the fourth character on either side, and recorded and unrecorded references.

In the test, only a recorded reference beside a border is missing from `BordersOfARun`.

## F-A8-02 · must · restore warnings (D3, D4)

The problem is real. Against the draft:

- **Tool limit.** The definitions take 1,963 and 1,989 of the 2,000 tokens of D4 §19 and CM-7. A plain `upms_restore_gaps` needs about 68.
- **Hidden dates.** The reply dates only the latest gap. A reader of a March record sees July (D1 F-49).
- **The owner's status** is grouped too, and core loses its wording of the ordinary gap.

The lead's rule is better. Only the owner's status then shows each gap's own dates. F-46 and F-49 hold: every gap lies inside the stated span. Say "in n intervals", or the line doubts the time between gaps. Three lines take 400 tokens in data and text. Estimate by reading: 20–40 program lines. Drop the edits to core §12.7, T13, T176 and D4 §§10.10, 19, 20.

Core §12.4, after "Key offers and deletion status carry the line too.":
> Several gaps with the same wording, that of §12.7 included, may share one line. It runs from the earliest start to the latest end, if the wording has one, and gives their number and the latest restore. The owner's restore status lists every gap singly.

D4 §14.4, after "Other listed replies carry it.", same paragraph:
> If several gaps with the same wording apply to a reply, give one line for them, in data and text: "records committed in ⟨n⟩ intervals between ⟨earliest t₁⟩ and ⟨latest t₂⟩ may be missing (⟨n⟩ restores, the latest ⟨id⟩)". For the other two wordings, use the earliest time and end with "(⟨n⟩ restores, the latest ⟨id⟩)". The latest is the one committed last. A single gap keeps its line.

W-122, add to the old case:
> With 60 gaps of each wording, each affected reply has one line per wording with the right number, start, end and latest restore; the first overview page and a key offer fit; the owner's status lists all.

Add the faults "take the latest start; count a gap that does not apply; merge two wordings; shorten the owner's list". C-14.4-36: "Unknown ends, shared lines and affected replies".

## F-A8-03 · should · checkpoint mark (D3, right owner)

A column is right. A checkpoint cannot be redacted (`redaction_target`), so it has no opening plan. Strike ", including in an opening plan". W-115:
> Check the separate mark after capture and correction; `notation` stays empty.

## F-A8-04 · must · scheduled deletions (D4)

**The lead is right.** `fit_page` sends direct entry to `_fit_frame`; in a probe 80,000 rows (10.7 MB) took two frames, none lost. A walk beyond 10,000 is not worth its lines: the list is ordered by time and the bulk delay is one hour. Keep the old sentence and add:
> The list may be cut to fit one frame, at most 10,000 deletions, 5,000 restricted names and 32 for each deletion (**initial defaults**). A cut gives the true authorized total. `deletion_status` pages through all restricted records of one deletion. Deletions left out appear as earlier ones leave the list.

W-129: "Follow `deletion_status` to the end of a deletion larger than one frame" for "Follow both direct-entry walks past the cuts". C-20-6: "the walk" for "both walks".

## F-A8-05 · must · page

It names no cost. New last sentences:

> 1. A yes accepts only passages that an independent check also finds undecided, also after a full rebuild.
> 2. A yes gives each kind of warning one line: how many, from when to when, and the latest. Your status lists each. Agents no longer see each gap's dates.
> 5. A yes keeps the first list short, with true totals and every restricted record of one deletion on further pages. Beyond 10,000 deletions, the rest appear as earlier ones finish.
> 6. (add) You can delete a wrongly tagged record and save it again if you have the text. Automatic clearing would break the rule that nothing is deleted without your confirmation.
