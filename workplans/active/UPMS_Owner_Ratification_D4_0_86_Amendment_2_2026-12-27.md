# UPMS owner ratification · Amendment 2 of D4 0.86 and evidence 1.90 (D-245)

27 December 2026 · SSDP 7.2.1 · D2, D3, D4 and evidence · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Do you ratify Amendments 2, 3, 4 and 6, all 26 votes, as recommended?" The owner answered **"Ratify all."** on 27 December 2026. D-245 to D-248 record the four amendments, one record each.

## 1. What is ratified

`UPMS_D4_0_86_Amendment_2_Draft_5_2026-12-27.md`, SHA-256 `19933d95f04f561c724634c5c9b34f1433747e23bbe8fed04791f70c19cce555` (tags, restore, limits and small corrections): the words marked "New" and the new rows, 17 votes: 1c, 1d, 2a/b, 4, 5a, 5b, 6a–c, 6d/e, 7a, 7b, 8a, 8b, 8c, 9, 10a, 10b and 10c, each as recommended. The page that was put to the owner has SHA-256 `64fd4ff040310fac975626384a8aefc2a442ad7fbf859eef0a1af03925687b89`; its text stands in section 4.

| Vote | Effect | Text changed by reading |
| --- | --- | --- |
| 1c, 1d | A question comes before a restriction tag is set; agents set none | D4 §§7.1, 8.1 |
| 2a/b | Restore from a folder that the owner names, and the changed fixed warning | Core §12.4; D4 §§14.4, 14.5; W-42 |
| 4 | The preview of a deletion names a key that is left over | D4 §12.6 |
| 5a, 5b | Key formats beside other scripts; no second check of the rest after a redaction | D4 §§8.2, 12.5 |
| 6a–c | The daily limits do not count local models | Core §14.2; D2 §7.3; annex R9, R15; D4 §§10.6, 16 |
| 6d/e | A warning, not a refusal, when a store outgrows the pilot limit | Core §14.2, AC1; D4 §16 |
| 7a, 7b | What answers say about gaps; the entries on each page of a preview | D4 §10.5; X31 |
| 8a, 8b, 8c | Suppression after a correction, closed records, a text that cannot be read | D4 §§12.4, 12.3, 9.5 |
| 9 | Index parts of another version during a rebuild | D4 §§9.3, 10.4 |
| 10a, 10b, 10c | Three sentences that said something else | D4 §§8.3, 8.2, 10.1 |

The files themselves are not edited. The status line of the draft still says "PROPOSED", because a ratified file is not edited. This record decides.

## 2. What it does not do

- It accepts no code and no test, and closes no evidence row. Where the program does something else, it must be changed and tested first.
- The two views that the page asks for were not votes and were not answered: whether a tag that was set by mistake may be taken back, and whether UPMS may clear a proposed name that nobody used. They stay open.
- Until vote 1 of D-247 is built, a tagged record cannot be deleted directly. The advice to set no tags stands.
- It merges, pushes and tags nothing.

## 3. Reviews

| Record | SHA-256 | Subject | Verdict |
| --- | --- | --- | --- |
| `UPMS_D4_0_86_Amendment_2_Sol_Review_1_2026-12-27.md` | `3cc1597645f57cc9686dfd6825f4d7bf4a0e73067820f912abbbbbd55fb10c7d` | draft 2 | NO-PASS as a package |
| `UPMS_D4_0_86_Amendment_2_Sol_Review_2_2026-12-27.md` | `60746d3e09ba12fa24587b74a05897499c1e279e77d4910d01872cd2819f53eb` | draft 3 | NO-PASS (1a/b, 3a/b, 6d/e); other votes PASS, some with named words |
| `UPMS_D4_0_86_Amendment_2_Sol_Review_3_2026-12-27.md` | `e3f053cfa1427697abf95022b3191cebdee337adbdb0f0be61fb358e35388ec3` | draft 4 | NO-PASS (1a/b, 3a/b, 11); all votes ratified here PASS, some with named words |
| `UPMS_D4_0_86_Amendment_2_Sol_Confirmation_2026-12-27.md` | `fd8f1548de25f79111651b03e1cb9b294a3d34279fcb54ed09b64795e7c91928` | draft 5 | PASS with named words for the owner page |

Codex read draft 5 itself; the words that it named changed only the owner page.

## 4. The owner's page

> **Decisions on Amendment 2 of D4 0.86 and evidence 1.90**
>
> 27 December 2026 · PROPOSED. Codex passed the text (draft 5) and named the changes that this page now has. I recommend **yes to all**. Joined letters are one vote. A yes adopts words, no program. Deleting tagged notes, clearing search words and records of opened backups are separate decisions and follow later.
>
> 1. **Restriction tags.** A tag hides a note from everyone, you too. You cannot select a tagged note for deletion. Deleting its source can still remove it. **Please set no tags for now.**
>    - 1c: Before a tag is set, the program says this and asks. Scripts need `--yes`.
>    - 1d: Agents can no longer set tags.
> 2. **2a/b: Restoring from a folder.** The program checks the backups in the folder that you name, also a remote one, and offers the valid one with the latest contents. Your fixed warning changes from "It has checked no other backup" to "No other backup was searched for cleaned notes or removals." *Other answer: no folder search; you find the file yourself.*
> 4. **A name left behind.** When a deletion leaves a name in the coordination list without another readable record, the preview tells you. The name stays.
> 5. **Secret keys.**
>    - 5a: Known key formats are refused also beside Chinese text, as in "密钥是AKIA…".
>    - 5b: When you remove words from a note, the rest is not checked again.
> 6. **Two limits on paper.**
>    - 6a–c: "100 model calls a day" would stop your searches. It will count only text-writing models and outside services; none is in use. Each search keeps its limits.
>    - 6d/e: Above 100,000 live versions of notes, 1 million live records or 10 GiB, your status shows a warning. Restricted records count too. Saving goes on within quota and disk reserve. The archive has to be reviewed and UPMS tested again for that size. *Other answer: agents can no longer save then.*
> 7. **What answers say.**
>    - 7a: A search says that some session has missing turns, not which one.
>    - 7b: Each page of a deletion preview counts the entries that it shows and lists them beside the text. You confirm after the last page.
> 8. **Three small rules.**
>    - 8a: A note that you put away stays away when you correct it.
>    - 8b: You can retract a finished record; new wording for it is refused.
>    - 8c: A text that cannot be read no longer blocks a new index, if it failed twice and another text of the same scope can be read at the switch. Searches report the gap.
> 9. **While the index is rebuilt,** searches no longer say "incomplete" when nothing is missing.
> 10. **Three sentences now match the program.**
>     - 10a: The mark for "language not yet detected".
>     - 10b: The key formats are fixed in the program, not in your settings.
>     - 10c: The next page uses the recorded question and filters, even if an agent sends others.
>
> **Your view, not a vote:**
> - Should you be able to take back a tag that you set by mistake? *I think yes.*
> - May UPMS clear a proposed name that nobody has used after some days, without asking? *I think yes.*

## 5. Independence

Claude wrote the drafts. Many of the new words are Codex's (GPT-6.2 Sol, another model family), from its reviews, and Codex cannot review its own words independently. This record states the owner's decision and accepts nothing on Claude's own authority.
