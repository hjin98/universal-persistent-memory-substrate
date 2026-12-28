# UPMS owner ratification · Amendment 7 of D4 0.86 and evidence 1.90 (D-249)

27 December 2026 · SSDP 7.2.1 · D3 (core and annex), D4 and evidence · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify all 14 points of Amendment 7 (draft 3)?" The owner answered **"Yes, ratify all"** on 27 December 2026.

## 1. What is ratified

`UPMS_D4_0_86_Amendment_7_Draft_3_2026-12-27.md`, SHA-256 `cd4e96fbf4b1a41317bd9f95f0329fc31e7c466e9711eeda54fdd5ea4f3c8b21`: the words marked "New" and the new rows W-115 to W-128, all 14 points, each as recommended. The page that was put to the owner has SHA-256 `0cbc4a293d3e7005007b829b311db1c5489372e588ce3363318665f8827927fb`; its text stands in section 4.

| Point | Effect | Text changed by reading |
| --- | --- | --- |
| 1 | No route searches the reference lists of checkpoints; a hit cites the whole checkpoint | D4 §§10.8, 12.2; annex R2; W-115 |
| 2 | The authority of a decision is shown only to a reader who may read it | Core §6.9; D4 §12.1; W-116 |
| 3 | `get_evidence` says where to find the records a decision rests on | D4 §10.8; W-117 |
| 4 | The owner can renew the approval of a changed processor after a restore | D4 §§14.1, 14.6; W-118 |
| 5 | Only escalated calls draw on the 30 seconds of a task | D4 §10.6; C-10.6-5; W-119 |
| 6 | A stopped reply counts as possible exposure, but does not show that a decision had a view | D4 §§12.6, 13.1; D2-status, C-12.6-22, C-13.1-6; W-120 |
| 7 | History marks what it withholds; `expand` says that it cannot open a readable body | D4 §§10.8, 18; W-121 |
| 8 | A restore gap without a known end says so, also in key offers and deletion status | Core §12.4; D4 §14.4; T13, BK-3, C-14.4-17; W-122 |
| 9 | A replaced standby or mirror stays accounted for until it is verified gone or the owner attests | Core §§12.7, 15 (T177); D4 §12.6; W-123 |
| 10 | A cancelled deletion no longer carries the outside-copy line | Core §12.7; D4 §12.6; W-124 |
| 11 | An own tagged record is shown with its deletion effect, with visible counts | Core §12.3; D4 §12.6; X11, X14, W-99, C-12.6-33; W-125 |
| 12 | `expand` marks the support of its text as unassessed | D4 §10.5; T160; W-126 |
| 13 | A quoted event shows the longest start of at most 240 bytes and marks a cut | D4 §11.1; W-127 |
| 14 | Direction marks and control characters are shown as codes | D4 §10.5; W-128 |

The files themselves are not edited. The status line of the draft still says "PROPOSED", because a ratified file is not edited. This record decides.

The draft raised points 2, 8 and 9 as SERIOUS CHALLENGES to D3. The owner's yes to these points answers them with the new words of core §§6.9, 12.4, 12.7 and 15.

## 2. What it does not do

- It accepts no code and no test, and closes no evidence row. W-115 to W-128 are open. Where the program does something else, it must be changed and tested first.
- **Order of building:** point 9 is due before the first live standby or mirror. The others have no date.
- Point 1 needs the index to be built once more. Until it is built, search can still tell of withheld references of a checkpoint.
- What the draft lists as "Left out" is not decided.
- D1, D2 and the pilot profile are unchanged.
- It merges, pushes and tags nothing.

## 3. Reviews

| Record | SHA-256 | Subject | Verdict |
| --- | --- | --- | --- |
| `UPMS_D4_0_86_Amendment_7_Claude_Review_1_2026-12-27.md` | `edd3cc254e663a655cd82d9ed4981a4be4f54881e924102de3db1451d38ee03a` | draft 1 | NO-PASS |
| `UPMS_D4_0_86_Amendment_7_Claude_Confirmation_2026-12-27.md` | `be228adaec9e74e8e312a00e06c877a30bc64df28369ae723d6bb3781a9bc196` | draft 2 | PASS with named words |

Draft 3 has the words that the confirmation named. Nobody outside read it again; a script found every changed place in the files in force.

## 4. The owner's page

> **Decisions on Amendment 7**
>
> 27 December 2026 · Proposed. Each yes adopts words and checks. Software acceptance comes later.
>
> **I recommend yes to all 14, with 9 built before the first live standby or mirror.** By reading the program, I estimate 455–945 lines before that work and 605–1,245 including it, plus tests.
>
> 1. **Checkpoint searches.** Stop revealing withheld references. Searches will also skip lists you can read. The index must be built once more.
> 2. **Decision authority.** Show the rule only to readers who may see it. To show an outside rule, save it as a note and cite that note.
> 3. **Decision basis.** Tell readers where to find the records they may see.
> 4. **After restore.** Let you renew approval for a changed processor when work is still waiting.
> 5. **Search time.** Keep today’s practice. Only requests needing extra engine time draw down the task’s 30 seconds.
> 6. **Possible exposure.** Show replies stopped before sending as possible exposure too. Such a reply alone cannot establish that a decision had a view.
> 7. **History.** Say when a body or references are withheld. Give a clear refusal when the reader can see the record but cannot open its body here.
> 8. **Restore warnings.** Say when the possible loss has no known end. This widens the earlier warning to offers of similar open records and deletion status. Many warnings can leave too little room for an offer.
> 9. **Replaced copies.** Account for an old standby or mirror until its copy is verified gone or you attest. This can delay deletion completion.
> 10. **Cancellation.** Stop saying content was deleted when you cancel.
> 11. **Restricted records.** Show you which named records go and which stay.
> 12. **Expanded passages.** Say when their support is unchecked.
> 13. **Short quotes.** Show the longest allowed opening of a quote and mark the cut.
> 14. **Display.** Show codes for invisible direction marks. Those codes will appear in some Arabic and Hebrew text, while ordinary letter joins still work.

## 5. Independence

Codex (GPT-6.2 Sol) wrote the drafts. Claude, another model family, reviewed them; the words that its confirmation named in point 11 are Claude's own, and Claude cannot review those independently. This record states the owner's decision and accepts nothing on Claude's own authority.
