# UPMS Evidence Specification, Change Map (Candidate 1.74 → 1.75)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.75 is bound with D4 0.73 and answers Astra's round three on the D-205 package (`UPMS_D205_Package_Independent_3_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_74.md` | `3d4eef43cbcf31c99978620e9c93a00a0bc6301a4666e33ea172ce4f81809a6b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_75.md` | `1bf927019104afc8da92363fbcb2b717c5dac26ce4bb60193e70b6dee57b3ac8` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D205-R3-01 | §6.6, §6.5: stated as open; no freeze under the inherited method. The replacement is D2's and, in its size and margins, the owner's |
| F-D205-R3-01 | CH-1 |

## Edits

### 1.75.1 title

Was:

````text
Slice 1a-core, Candidate 1.74

````

Now:

````text
Slice 1a-core, Candidate 1.75

````

### 1.75.2 revision 1.75 note

Was:

````text
three summaries follow their clauses (F-D205-R2-01 to -04). Appendix B's counts are unchanged.

Change maps:
````

Now:

````text
three summaries follow their clauses (F-D205-R2-01 to -04). Appendix B's counts are unchanged.

**Revision 1.75** is bound with D4 0.73 and answers Astra's round three (`UPMS_D205_Package_Independent_3_Astra_Review.md`, NO-PASS for 1.74): the interval method of §6.6, inherited from the accepted text, is stated as open, and no plan may be frozen under it (SC-D205-R3-01); 1.74's bound for constant samples and its simulation are withdrawn into that question; CH-1 pins leading white space (F-D205-R3-01). Appendix B's counts are unchanged.

Change maps:
````

### 1.75.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_74_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_75_Change_History.md`; for 1.55
````

### 1.75.4 bound with

Was:

````text
Candidate_0_72.md` ("D4 §n")
````

Now:

````text
Candidate_0_73.md` ("D4 §n")
````

### 1.75.5 bench plan

Was:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_5.md` is part
````

Now:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_6.md` is part
````

### 1.75.6 §6.6 the interval method (SC-D205-R3-01)

Was:

````text
where B-best is the best baseline among those that ran on every episode of that category; each of them must meet the bound, so the choice cannot hide a regression. A baseline that ran on part of a category is reported on the common episodes and does not gate. Intervals count half of the ties in the bias correction, means are compared as exact fractions, and which baselines cover a category is frozen before any result exists: a missing result of such a baseline is incomplete evidence, never a partial comparison. **A constant sample** (every paired difference equal to one value `c`) has no bias-corrected interval, and its bootstrap spread of zero is not its uncertainty. Its endpoints are the worst case that `n` equal episodes leave open: with `p = 1 − 0.025^(1/n)`, the upper endpoint is `c + p·(1 − c)` and the lower is `c − p·(1 + c)`, since differences lie in [−1, 1] and at most a share `p` of the population can differ from `c` at that confidence. The result is labeled `constant`. **False-pass rate.** Before the freeze, the whole decision rule is run on simulated populations at the planned episode numbers: a six-point regression in one category, once spread evenly and once concentrated in rare large losses, beside a strong improvement elsewhere; and no improvement at all. The share of samples that pass is reported for each. If any exceeds 5%, the episode numbers or the rule are changed in a reviewed revision before the freeze, never after results. Results are read against the frozen episode and question roster (§6.5), and any difference refuses the analysis. 
````

Now:

````text
where B-best is the best baseline among those that ran on every episode of that category; each of them must meet the bound, so the choice cannot hide a regression. Which baselines cover a category is frozen before any result exists: a missing result of such a baseline is incomplete evidence, never a partial comparison. A baseline that by design covers part of a category (B2) is reported on the common episodes and does not gate. Means are compared as exact fractions, and results are read against the frozen episode and question roster (§6.5); any difference refuses the analysis. **Open: the interval method (SC-D205-R3-01).** At this design's category sizes, the bias-corrected interval does not establish the regression condition: a sample without the rare large losses of a population that does regress can pass, whether its differences are constant or not. So **no plan is frozen, and no qualifying measurement is made, under this method** until a reviewed revision, with D2 as its owner, replaces it and states the population family, the assurance, the episode numbers and a validation in which the challenged condition alone decides. Until then a sample whose interval is undefined is inconclusive, and every result of these programs is a development result. 
````

### 1.75.7 §6.5 freeze

Was:

````text
Before the first qualification attempt, one record names:
````

Now:

````text
Once §6.6's open question is settled, and before the first qualification attempt, one record names:
````

### 1.75.8 CH-1 (F-D205-R3-01)

Was:

````text
| CH-1 CHUNK-1 | D4 §9.7 items 1 to 4, 6; §9.3 | Chunk every F-STRUCT text and 1,000 F-ENV revisions under versions 1 and 2 with the production chunker, twice, and with the reference chunker (§2.2); then change **each** constituent of the embedding version in turn (model hash, tokenizer hash, numeric form, prefix rule, header rule, chunker parameters, rendering vectors) and run a plan before A is rebuilt | Under version 2: every byte of each revision is in a chunk; chunks are disjoint outside the last-resort windows; no chunk crosses a revision boundary, a heading line or a fenced code block; `# A` … `## B` gives two chunks with heading paths `A` and `A > B`; a region that fits 256 tokens is one chunk; no unit inside one region that fits is split; no chunk exceeds 256 tokens of the version's tokenizer. Under version 1, and for a too-long sentence under version 2: the windows of D4 §9.7 item 3's rule, byte for byte, over fixtures whose boundary token falls inside a character (300 `㌕`, whose first three windows are the characters [0, 85), [74, 159) and [148, 233)) and whose window counts more than 256 tokens alone. F-STRUCT's expected byte ranges include a two-line underlined heading, a fence inside a list item, white space before the first heading and after a fence, nested list items and a one-column table. Repeated runs and the reference agree byte for byte. After each constituent change the plan uses no segment of the old version and scans or reports the rest as §9.3 states | Fixed windows under version 2; a chunk crossing a heading; a trailing run left out of every chunk; an embedding version that omits the header rule, or any other constituent |

````

Now:

````text
| CH-1 CHUNK-1 | D4 §9.7 items 1 to 4, 6; §9.3 | Chunk every F-STRUCT text and 1,000 F-ENV revisions under versions 1 and 2 with the production chunker, twice, and with the reference chunker (§2.2); then change **each** constituent of the embedding version in turn (model hash, tokenizer hash, numeric form, prefix rule, header rule, chunker parameters, rendering vectors) and run a plan before A is rebuilt | Under version 2: every byte of each revision is in a chunk; chunks are disjoint outside the last-resort windows; no chunk crosses a revision boundary, a heading line or a fenced code block; `# A` … `## B` gives two chunks with heading paths `A` and `A > B`; a region that fits 256 tokens is one chunk; no unit inside one region that fits is split; no chunk exceeds 256 tokens of the version's tokenizer. Under version 1, and for a too-long sentence under version 2: the windows of D4 §9.7 item 3's rule, byte for byte, over fixtures whose boundary token falls inside a character (300 `㌕`, whose first three windows are the characters [0, 85), [74, 159) and [148, 233)) whose window counts more than 256 tokens alone, and whose text begins with white space (three spaces before 300 `㌕`, whose first window is the characters [0, 88)). F-STRUCT's expected byte ranges include a two-line underlined heading, a fence inside a list item, white space before the first heading and after a fence, nested list items and a one-column table. Repeated runs and the reference agree byte for byte. After each constituent change the plan uses no segment of the old version and scans or reports the rest as §9.3 states | Fixed windows under version 2; a chunk crossing a heading; a trailing run left out of every chunk; an embedding version that omits the header rule, or any other constituent |

````
