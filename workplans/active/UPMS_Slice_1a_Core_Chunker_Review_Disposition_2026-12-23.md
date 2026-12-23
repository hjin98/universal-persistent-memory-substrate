# UPMS Slice 1a-core · chunker of D4 0.85 §9.7 · disposition of the Claude review

23 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6), as integrator under D-147. It reads ratified text and changes none. The product owner may overrule it.

**Reviewed:** commit `6100052`. **Review:** `UPMS_Slice_1a_Core_Chunker_Claude_Review_2026-12-23.md`, SHA-256 `b0fbc3af26793572bda9a09cb1d0708a0607c5e461b1853db668197808f87a80`, NO-PASS. All seven findings are accepted. The integrator repeated the inputs of F-CH-01, -02 (U+3000) and -03 with the pinned tokenizer and saw the same ranges.

| Finding | Disposition |
|---|---|
| F-CH-01, an empty chunk | **Repair, blocks.** Every chunk has `start < end`. The worker also must not fail on a locator without a span: one bad record may not stop the others. |
| F-CH-02, chunks of white space only | **Repair, blocks.** All four rows of its table, the two older ones included. |
| F-CH-03, a fitting list item is split | **Repair, blocks.** |
| F-CH-04, -05, -06 | **Repair.** Embedding identities are kept, so the time to be right is before vectors are built. If -06 has no plain answer in CommonMark's strategy, say so and leave the case out of the tests. |
| F-CH-07, test gaps | **Repair** the eight real gaps. |

**One owner for the text between units.** The review traces the three blocking defects to four places that each decide who owns it. The repair uses one rule in one place, not three patches.

**SC-CH-01 stands.** Its example is replaced by the review's: a blank line after the U+0085 line. It goes to the D4 owner with the two neighbouring open points of the review (quotation lines that hold only their markers; a line of white space at the edge of a paragraph) as one small revision of §9.7's Coverage clause. The proposed sentence is not in force. Until it is ratified, where the ratified clauses cannot all be met, the code keeps the maximum, a fitting unit and every byte, and lets the white space begin the next chunk. That is what the sentence would ask for.

**Stored vectors of earlier code.** The identities stay (§9.7 items 1 and 3). An instance that holds A segments built before this change needs `upms rebuild --tier A` for each version it holds, before it serves or is measured. This goes into the owner's hand-off list. No instance is deployed.

**The oracle.** The review found five errors in the reference chunker, which Claude wrote. Claude repairs them from the text of §9.7 and the two Markdown specifications, apart from this work, and Codex reviews that repair.

**The unsteady T04 test** is an older race of the test and not of the chunker. It gets its own look; the log must first say which condition fired.
