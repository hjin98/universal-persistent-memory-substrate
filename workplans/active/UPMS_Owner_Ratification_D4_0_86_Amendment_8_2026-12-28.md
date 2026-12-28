# UPMS owner ratification · Amendment 8 of D4 0.86 and evidence 1.90 (D-250)

28 December 2026 · SSDP 7.2.1 · D3 (core), D4 and evidence · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify points 1, 2, 3 and 5 of Amendment 8?" The owner answered **"Yes, ratify all four"** on 28 December 2026.

## 1. What is ratified

`UPMS_D4_0_86_Amendment_8_Draft_3_2026-12-28.md`, SHA-256 `e964f2baab29b98d554094ff4e226d1f0fe7849e1c736f9a5ff522c2874aa5c2`: the words marked "New" in points 1, 2, 3 and 5, with the new row W-129.

| Point | Effect | Text changed by reading |
| --- | --- | --- |
| 1 | T145 accepts a span left undecided at a border, but only where the independent reference leaves exactly the same spans undecided | Evidence T145 (oracle, planted faults, note) |
| 2 | Restore warnings of one wording share one line with their number, earliest start, latest known end and latest restore; the owner's status lists each | Core §12.4; D4 §14.4; W-122, C-14.4-36 |
| 3 | The marks of the searchable part of a checkpoint get a field of their own, `checkpoint_part` | Core §5.1; D4 §5.2; W-115 |
| 5 | The list of scheduled deletions may be cut at 10,000 deletions, 5,000 restricted names and 32 for each deletion, with true totals and pages for each listed deletion | D4 §12.6; C-20-6; W-129 |

The files themselves are not edited. The status line of the draft still says "PROPOSED", because a ratified file is not edited. This record decides.

The draft raised point 1 (F-B79-01) as a SERIOUS CHALLENGE to the evidence owner and point 3 (F-RP103-06) as one to D3. The owner's yes answers both with the new words.

## 2. What it does not do

- It accepts no code and no test, and closes no evidence row. Where the program does something else, it must be changed and tested first.
- Point 4 (older checkpoints) and points 6a and 6b (taking back a tag; clearing an unused proposed name) had no vote: the draft changes no text there, and today's rules stay.
- D1, D2, the annex and the pilot profile are unchanged.
- It merges, pushes and tags nothing.

## 3. Reviews

| Record | SHA-256 | Subject | Verdict |
| --- | --- | --- | --- |
| `UPMS_D4_0_86_Amendment_8_Claude_Review_1_2026-12-28.md` | `4601a923d37bfd6b39f659180704529f615832e4e08f2a091c27f81ec642baea` | draft 1 | NO-PASS for 1, 2, 5 and the page; PASS with words for 3; PASS for 4, 6a and 6b |
| `UPMS_D4_0_86_Amendment_8_Claude_Confirmation_2026-12-28.md` | `2bbb52590291d4911d7ccfd675c555d10beadfb4adffe1491031c5fc19a050dc` | draft 2 | PASS with named words |

Draft 3 has the words that the confirmation named. Claude compared drafts 2 and 3: only the four named places differ. Nobody outside read it again; a script found every changed place in the files in force.

## 4. What the owner saw

The owner decided on this summary, which Claude gave in the conversation:

> | Point | What a yes does | What it costs |
> | --- | --- | --- |
> | **1. Search test** | Today a correct program can fail this test when it rightly says it cannot tell whether words cross a break between two passages. The test would accept such cases, but only where an independent check finds exactly the same ones. | Test changes only |
> | **2. Restore warnings** | After many incomplete restores, the warnings can fill a whole reply. Each kind would become one line: how many gaps, from when to when, and the latest restore. | Agents no longer see the dates of each single gap. Your own status still lists every gap. |
> | **3. Checkpoint marks** | The marks that say which parts of a checkpoint can be searched get their own field. Today they sit in a field meant for mathematical notation. | A small storage change with the next update |
> | **5. Scheduled deletions** | The list may be cut at 10,000 deletions, 5,000 restricted names in all and 32 names per deletion. It gives the true totals, and you can page through all restricted records of any listed deletion. | Deletions beyond 10,000 only appear once earlier ones leave the list |

The page that Codex wrote for the same decision (SHA-256 `43a6830b9c1cb99e33fd95c935fc6cdb7a3a5d88314111ce0b5df6b6425df6e7`) says the same at more length. It was not shown word for word:

> **Decisions on Amendment 8**
>
> 28 December 2026 · Proposed. A yes adopts words and checks. Software acceptance comes later.
>
> **I recommend yes on 1, 2, 3 and 5. Keep the current rules for 6a and 6b.** By reading the program, I estimate 65–155 lines plus tests and a storage update.
>
> 1. **Search checks.** A test can fail when a search correctly cannot decide whether words cross a passage break. A yes accepts only the passages an independent check also finds undecided, including after a full rebuild.
> 2. **Restore warnings.** Many warnings can fill a reply. A yes gives each kind one line with the count, the dates that bound those gaps and the latest restore. Ordinary replies lose the individual dates when gaps are grouped. Your status still lists every gap separately.
> 3. **Checkpoint marks.** The program uses the field for mathematical notation to mark what a search may use. A yes gives those marks their own field in the next storage update.
> 4. **Older checkpoints.** The build can miss old checkpoints. The current rule already requires searching their retained text. There is no old store in use.
> 5. **Scheduled deletions.** A yes allows short lists with exact totals and further pages for the restricted records of one listed deletion. Beyond 10,000, an omitted deletion can appear once enough earlier ones leave, if it is still scheduled.
> 6. **Mistaken tags and unused names.** Nobody can take back a tag today. As the sole owner you can delete a wrongly tagged record and save it as a new record if you still have the text. Automatically clearing an unused proposed name would require changing the rule that deletion needs your confirmation.

## 5. Independence

Codex (GPT-6.2 Sol) wrote the drafts. Claude, another model family, reviewed them; some words of points 1, 2 and 5 are Claude's own, and Claude cannot review those independently. This record states the owner's decision and accepts nothing on Claude's own authority.
