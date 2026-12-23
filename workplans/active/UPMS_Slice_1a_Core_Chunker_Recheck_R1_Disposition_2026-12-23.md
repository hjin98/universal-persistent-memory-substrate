# UPMS Slice 1a-core · chunker of D4 0.85 §9.7 · disposition of the Claude recheck of R1

23 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6), as integrator under D-147. It reads ratified text and changes none. The product owner may overrule it.

**Reviewed:** commit `3b4505f`. **Review:** `UPMS_Slice_1a_Core_Chunker_Claude_Recheck_R1_2026-12-23.md`, SHA-256 `658b5b3cdd65931d50710e1a7e16f3bb9e527bb056709cf4946b6e899366d524`, NO-PASS on one defect. F-CH-01 to -07 are closed. All four new findings are accepted. The integrator repeated the first input of F-CHR1-01 and saw the cut inside the heading.

| Finding | Disposition |
|---|---|
| F-CHR1-01, a fitting heading or paragraph is cut because of a `>` line | **Repair, blocks.** The reviewer is right that an open point does not override a stated rule. |
| F-CHR1-02, two rules without a test | **Repair**: both inputs, and cases for the other surviving edits where the code they concern stays. |
| F-CHR1-03, the path of a white-space chunk | **Falls away in version 2** if the amendment below is ratified, since no such chunk is left beside other text. Version 1 embeds no path; nothing changes there. |
| F-CHR1-04, a fitting paragraph below a bare list marker is split | **Repair.** The same rule covers it. |

**SC-CH-01.** Claude's draft of an amendment to §9.7 changed after this review began, so the review's remarks on the first draft are answered by the present one. It has two parts: version 2 reads U+0085 as a space, so white space between units costs no token; and a run of lines that belongs to no block, such as `>` alone on a line, is a unit of its own. With that, `_runs` and `_with_gaps` need no rule for a gap that does not fit. The draft is under outside review and is not in force. The next code round builds on it only after that review passes, and nothing is accepted before the owner has ratified it.

**The reference chunker** was rewritten for that draft. It keeps the headings and paragraphs of F-CHR1-01, -02 and -04 whole. It is under the same review.
