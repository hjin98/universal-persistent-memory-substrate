# Recheck of the Slice 1a-core chunker, repair R1 · 23 December 2026

## Verdict: NO-PASS, on one narrow defect

All seven old findings are closed. No empty chunk, gap, wrong order or chunk above the maximum was found in 476,500 generated texts. In 1,821 whole project documents no chunk holds only quotation markers. The worker guard holds. Speed and memory are as before.

One rule of the ratified text is still broken, and R1 made it worse: a heading that fits can be cut when a line with only a quotation marker (`>`) follows it. The code before R1 kept such headings whole. The repair removes four lines.

**Who reviewed.** Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code. Claude also wrote the D4 text, the reference chunker and the draft amendment, so this is outside review of the code only. SSDP 7.2.1. It accepts nothing.

## Subject

Commit `3b4505f`, as an export. I changed no subject file.

| File | SHA-256 |
| --- | --- |
| `src/upms/chunks.py` | `bb785c24d34bc9e411a32d5167fd2852595a3e6d9b0b6b35c40b00e711617155` |
| `src/upms/chunk_markdown.py` | `4d8f729a0c7f630404743b501aee44c0b804765f6afa6d267d7052e5192a5979` |
| `src/upms/worker.py` | `20d440ca3d4ee77dded7d1ada31449bbd1eb16247a856a2783dd9956087829f9` |
| `tests/test_chunk_structure.py` | `25bfe93c562ae889a9cd00b1cc889cfee692932892b75a9d1664206cd63fc095` |
| `tests/test_increment10b_db.py` | `be6bf4809fe38e8ea30c81a2b2d64abedc8f448f7015655ec3c9a2dbe9c43cfc` |
| `tests/review_mutants.py` | `9fb33c8a1c74680dad4ee309f80209bc81366dd270578abaef70a7d2447090a4` |
| D4 0.85 | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |

The first five match the author's report. `review_mutants.py` does not (the report has `cf0d7491…`), because this export also holds the search round's entries. The chunker entries in it still work.

## SERIOUS CHALLENGE

I raise no new one. SC-CH-01 stands, and the author's extension of it is right:

- **Nothing after the gap.** A 256-token heading, then a U+0085 line, then the end of the record. The gap has no neighbour that can take it. I repeated it: `[heading] [gap]`.
- **Both neighbours full.** Two 256-token paragraphs with a U+0085 line between them. I ran it: 256, 3 and 256 tokens.

In both cases a chunk of white space is the only result that keeps the maximum, the fitting unit and every byte. 0.85 does not forbid such a chunk; only the brief did.

## Findings

### F-CHR1-01 · medium · blocks · a fitting heading or paragraph is cut because of a `>` line

**Rules (§9.7 item 3).** "no chunk boundary falls inside them unless the heading alone exceeds the maximum" and "A unit wholly inside one region that fits the maximum is never split".

**Cause.** `_runs` in `chunks.py` joins a gap that is not white space to the unit before it, or to the first unit, before it asks whether the unit fits. White space has a fallback for a full unit. Marker lines have none.

**Failing cases, run at the real maximum of 256.**

| Input | R1 | Before R1 |
| --- | --- | --- |
| `"> " + 120×"one " + "\n> " + 131×"one " + "\n> ---\n>\n> text here\n"`; the heading alone counts 256 | `[0,483) [483,1030)`: cut inside the heading | `[0,1016) [1016,1030)`: heading whole |
| The same with 128 in place of 131 (heading 253 tokens) and four `>` lines | cut at 483 | heading whole |
| A one-line quoted heading of 256 tokens with several sentences, then `>` | cut at 739 | heading whole |

A paragraph is cut in the same way. That is older than R1, and the earlier review recorded it as open text. I differ from it here: 0.85 does not say who owns a marker line, but it does say that a fitting unit is never split and that a fitting heading is never cut. An open point cannot override those two sentences.

**How often.** Rare. It needs a unit within a few tokens of 256. It did not occur in the project's own documents.

**Smallest repair.** Let `_with_gaps` own every gap, as the disposition ordered ("one rule in one place"). In `_runs`, replace the four lines that attach a gap that is not white space with `yield pending`. I tried this on a scratch copy:

- The three cases above are right, and so is point (a) below.
- The 62 tests of the four chunk modules pass.
- 183 project files give the same chunks as before.
- A marker line can still stand alone when it fits neither neighbour.

Add the first case as a test.

**The draft amendment has the same fault.** Its point 1 says that a marker line "belongs to the block before it". For a full heading that brings SC-CH-01 back. The sentence should give marker lines the same fallback as white space. The reference chunker cuts these headings too.

### F-CHR1-02 · medium · does not block alone · the tests miss two of the rules this repair is about

Each of these single edits passes all 62 tests of the four chunk modules, and each gives a wrong result at 256:

| Edit | Result |
| --- | --- |
| In `_runs`, drop the clip of a unit's start to its region | `"-\n  # " + 300×"one " + "\n  text\n"` gives the empty chunk `[2,2)`, which is F-CH-01 again |
| In `_with_gaps`, drop the check that a gap and the next unit fit together | Two 256-token paragraphs around a U+0085 line give a chunk of 258 tokens |

**Repair.** Add both inputs as tests. Seven more edits of other rules also survive and change results at small maxima: no trimming of trailing blank lines; fences trimmed; headings trimmed; no clip in the descent through same-line items; the test for a single child that is not a paragraph; the item's own text after its last nested item; and the blank-line rule for an item that holds only an empty quotation.

### F-CHR1-03 · low · does not block · a chunk of white space gets the next heading's path

This is the integrator's point (b); see below. The reference in `tests/` reads version 1 the same way, so the code and that reference must change together.

### F-CHR1-04 · low · does not block · a fitting paragraph below a bare list marker is split

`"-\n  " + 126×"one " + "end.\n  Then " + 126×"one " + "\n\n  " + 100×"two " + "\n"`: the first paragraph counts 256, and 257 with the `-` line. R1 cuts it at 513. R0 did the same. `_units` goes from the item straight to sentences when its only child is a paragraph.

**Repair.** Descend to that child when it does not cover the whole range. With this and the repair of F-CHR1-01, the scratch copy split no fitting block in 90,000 texts, apart from unclosed code fences whose own blank U+0085 lines take them over the maximum. Those are not errors.

## The two differences the integrator saw

**(a) Marker-only lines beside nested items: the difference is real, and it is not limited to small maxima.** At 256, `"- " + 100×"lead " + "\n  - " + 210×"one " + "\n>\n> " + 230×"two " + "\n"` gives a chunk that holds only `>` and a line end, `[1348,1350)`. It gets a vector of its own. The reference puts the line in the chunk before. 0.85 does not decide this, so it is no breach by itself, but the chunk is useless. R0 did the same. The repair of F-CHR1-01 removes it.

**(b) The path of a white-space chunk: the code is wrong.** For `"# A\n\n" + 255×"one " + "\n\n\x85\n\n# B\nx\n"` the white-space chunk lies in A's region, yet its header reads `cli | B`. `expand` puts the same bytes in section A. §9.7 item 4 asks for the headings "whose sections contain it", and B's section holds no byte of it. "White space at the chunk's start aside" does not say what is left when all of it is white space, so point 3 of the draft is useful. The fix is one line: when the whole chunk is white space, look up the path at its start.

## Old findings

| Finding | State | Check |
| --- | --- | --- |
| F-CH-01 | Closed | Both inputs give no empty chunk; the capture and worker tests pass |
| F-CH-02 | Closed | All four rows, with U+00A0 and U+3000 |
| F-CH-03 | Closed | The item stays whole |
| F-CH-04, -05 | Closed | Right heading, region and section |
| F-CH-06 | Closed | `- Title`. This follows CommonMark's strategy: the paragraph is open, and an empty item cannot interrupt it |
| F-CH-07 | Closed | All eight entries are killed by their named tests. F-CHR1-02 lists new gaps |

## The other questions

**Old against new on project files.** 2,190 files up to 60,000 characters each, and 297 longer Markdown files whole. Version 1 never differs. Version 2 differs in three files, always in one window of a single line above 256 tokens. R0 cut the line together with the blank line after it; R1 cuts the line alone. That moves one boundary by one character, and R1 is right. On the 1,854 Markdown and text files among the 2,190, R1 and the repaired reference agree everywhere.

**Worker guard.** I ran a record of three spans with an injected locator without spans.

| Case | Result |
| --- | --- |
| Bad record between good ones in one batch | The good ones are published; the bad one is on the retry list with `index_input` |
| Small segments, so the bad record is resumed from a continuation | Vectors published earlier stay; later records are published |
| Seven rounds with the fault | No duplicate; the attempt count rises. The existing backoff doubles to a limit of 256 s and does not end |
| Fault removed | All 10 chunks stored, each once; the retry list is empty |
| Rebuild with the fault | The first build publishes nothing, the second publishes the others. This is the existing rule for a failed span |

The guard gives up all spans of the record in that attempt, also those before the fault. That is acceptable, because the chunker can no longer produce such a locator from a capture's spans, which cover the text.

**Time and memory.** 69 slow inputs at 100 and 400 KB, old and new in turn. The ratio new to old is 0.56 to 1.28; the high end is a case of under a second. The largest longer case is 1.15 (5.4 to 6.2 s for 400 KB of nested items with U+0085 lines). Growth is linear. One case shows a factor of 6, in both versions, at under 0.1 s. Peak memory is equal within 2 MB, except one nested case where the new code uses 12 MB less.

**The ASCII shortcut.** Right in 96,228 combinations of 27 endings (added tokens, combining marks, controls, U+0085), six line ends and up to 11 gaps. It saves up to 17 % on prose and changes no result.

**Size.** `_runs` can lose four lines (F-CHR1-01). The small cache saves at most about 11 %, on short repeated units; it could go, but it does no harm. Nothing else stands out.

**Search round.** No conflict found. Search calls `split` as before, and a chunk without spans adds nothing to its counts.

## What was run

Everything at `nice -n 19`, usually at most six test processes, for short times up to nine; host load 8 to 21 on 32 cores.

- **Generated texts, R1 against the repaired reference:** 141,500, at maxima 5 to 20 and 256.
- **Generated texts, my own rule checks only:** 335,000. The two runs together hold 24,500 texts at 256. English, Chinese, mixed, CR, CRLF and odd white space.
- **Generated texts, R1 against R0:** 18,000.
- **Every difference shown** came from marker lines, point (b), or an error of the reference: it can cut a fitting nested item when a blank line stands before a bare list marker (seen at a maximum of 7).
- **Tests:** `test_chunk_structure` 31, `test_reference_chunker` 8, `test_increment10b` 18, `test_increment16c8b` 5, `test_increment10b_db` 39, and `test_increment16c8d_db` with `test_increment11e_db` 27. All pass. The last three ran over TCP.
- **Registered mutants:** 47 entries for the two chunk files and the guard. 44 were killed by the named test. For the other three my tool did not look in the module that holds the test; I rely on the author's log for them.
- **My mutants:** 35 in the chunker, 11 killed and 24 not. Of the 24, 11 change results (nine under F-CHR1-02, and two on the lines that F-CHR1-01 removes) and 13 showed no difference in 20,400 texts each. Four in the guard: three killed, one without effect.

I checked the earlier reviewer's text generators and mutant tool and wrote my own rule checks and mutants.

## Not examined

- Tests that need Unix sockets, which my sandbox blocks, and the modules not named above. For those I rely on the author's logs.
- The D4 text, the reference and the draft amendment as subjects, beyond the points above.
- Full CommonMark and GFM conformance. I had no third parser and judged from the specifications as I know them.
- Inputs above 4 MB, the search round's own changes, search quality, deployed indexes, and the author's own timings and counts.

## Required answers

- **Material findings:** the four above. I launched no agents.
- **Realized results and null envelope:** yes, development evidence only. I examined chunk ranges, counts, paths, stored fixture vectors, retry rows, timings and mutant outcomes. Not examined: the list above.
- **Variants:** R0, R1 and the repaired reference; three states of one scratch prototype, changed after seeing results; 39 mutants of my own and 47 registered ones. Selection was by the clauses of §9.7. The seeds were partly reused between R1 and the prototype, and there was no held-out set. How many variants the author tried is known only from the author's report (at least eight).
- **Recorded tensions with accepted D1/D2 authority:** not applicable. No judgment here rests on D1 or D2; the governing text is D4 0.85 §9.7.
