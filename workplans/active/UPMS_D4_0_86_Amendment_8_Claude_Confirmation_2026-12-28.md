# Amendment 8 of D4 0.86, draft 2: confirmation

28 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6)

Draft `e3f7b6b4d5910a3394d196cdf56fb7180cc6e64beea3c705b05c1cbcf3dc31a6`
Page `43a6830b9c1cb99e33fd95c935fc6cdb7a3a5d88314111ce0b5df6b6425df6e7`

| Vote | Verdict |
| --- | --- |
| 1 | PASS with 06 |
| 2 | PASS with 07 and 08 |
| 3 | PASS |
| 4 | PASS, no text |
| 5 | PASS with 09 |
| 6a, 6b | PASS: keep the rules |
| Page | PASS |

F-A8-01 to -05 are closed. `apply2.py` finds 195 earlier and 14 new anchors, each once. No must is left.

"Solely at a border" and "comparison identities" are right (D4 §9.1).

## F-A8-06 · should · wrong section (also in my words)

D4 §10.2 is the plan compiler and says nothing of undecided spans. §10.4 does: a span whose atom §9.1 leaves unknown "counts as not evaluated". In note T145, Agreement, for "D4 §§9.1 and 10.2":
> D4 §§9.1 and 10.4

## F-A8-07 · should · commentary in the rule (D4 §14.4)

"The dates bound the gaps. The warning concerns … within those bounds." stands outside the quoted line, so no reply prints it. No row can test it, and "in ⟨n⟩ gaps between" already says it. Strike both sentences. The next one leaves open whether "(restore ⟨id⟩)" stays. For it:
> For either wording without a known end, use the earliest start, and "(⟨n⟩ gaps, latest restore ⟨id⟩)" in place of "(restore ⟨id⟩)".

## F-A8-08 · should · core must keep the content (D3)

Core §§12.4 and 12.7 give each gap its own line. The new sentence hands the exception to D4 without saying what a group must still tell. For "Group applicable gaps of the same wording under D4 §14.4.":
> Applicable gaps of the same wording, that of §12.7 included, share one line with their number, earliest start, latest known end and latest restore (D4 §14.4).

## F-A8-09 · should · the limits (D4 §12.6)

"May cap … to fit one frame" forbids a cut that the frame does not need. The program cuts the 33rd name of a single deletion, and W-129 tests that. For "may cap scheduled deletions and restricted names to fit one frame,":
> may, to fit one frame, list at most 10,000 scheduled deletions, 5,000 restricted names and 32 for each deletion (**initial defaults**),
