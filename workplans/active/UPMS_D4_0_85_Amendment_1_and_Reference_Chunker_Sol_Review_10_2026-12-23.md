**Amendment 1 draft 10 — NO-PASS.**  
**Reference chunker, Markdown parser and fixed cases — PASS for the round 10 changes.**

23 December 2026 · SSDP 7.2.1 · Codex outside review of Claude’s work. The exact runtime model label was unavailable to verify. The D4 0.85 and evidence 1.89 hashes match [D-209](UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md).

## SERIOUS CHALLENGE · Apply the model limit after cutting the text

Point 1 says “A stored text whose whole model input … is longer … is not embedded.” This can reject the whole rendering or reject just an individual passage after cutting. §9.4 and CH-3 require the latter order. A rendering with 600 `one` words takes **605** positions if assembled whole. Its three lawful windows take **261, 261 and 157**. Whole-text refusal loses the later facts that CH-3 requires the search to find. Long inserted explanations can reach this case. Apply the check to each final assembled passage, after chunking and any rendering windowing. Keep other valid passages, and count affected eligible spans under §10.5 when a passage of the served version lacks a published vector. The product’s model guard itself accepts 512 positions and refuses 513 before inference. [Point 1](../../scratch/new/amendment-draft10.md#text) · [D4 §9.4](UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md#94-renderings-contract) · [Counts](../../scratch/round10-sol/rendering.log)

## Findings by weight

1. **High · Header shortening needs a rule for fewer than 48 source tokens.** Point 5 now counts the whole header without specials and drops headings from the root. A sole 42-token heading of `one` words with `captured_turn` makes a 49-token header. “One of its last 48 tokens” leaves the short list implicit. Using all 42 starts gives the product’s 48-token header with 41 words and two spaces after `|`. Requiring a list of 48 gives no such list. Say “try the source starts of the last `min(48, token count)` tokens in order, earliest first.” This can occur on ordinary long headings. [Header probe](../../scratch/round10-sol/fixtures.log)
2. **Medium · Round 9’s transition fixture is still open.** CH-1 says it “checks that segments, deltas and continuations” of the earlier identity are unused. Its setup still could exercise an empty old delta and no old continuation. Seed a published segment, a delta entry and a live continuation for old version 2, then exercise all three under the amended identity during rebuild. The rule already bars their use. This is a changeover test and can be specified before the product round. [Round 9 finding 3](../../scratch/round9/review.md#findings-by-weight) · [Point 7](../../scratch/new/amendment-draft10.md#text)
3. **Medium · The Effect sample needs its inputs and cut stated.** The draft says “counted 240 of the project’s files” and reports **74, 3–60, median 6**. Those numbers match the supplied result list. The script takes only the first 60,000 decoded characters and counts the symmetric difference of the two range sets. Replaying it on the export cuts 42 of the 240 files and gives **72, 3–76, median 6**. A different source inventory can change the seed-9 sample. Bind the original input list and identify the cut and counting rule, or cite the bound export replay. Long technical workplans are common in this sample. [Author script](../../scratch/new/diff.py#L7) · [Replay](../../scratch/round10-sol/author-script-replay.log) · [Export sample](../../scratch/round10-sol/sample.tsv)

Round 9’s missing list runs and region limit are closed. Both new cases follow from the text. The opening list run costs 111, the nested item 101 and the closing run 71. The first pair exceeds 200 and the second fits, giving ends **443, 1138**. CommonMark keeps the NEL line in the setext heading. Its region begins at 7, its 256-token heading stays whole, and the following paragraph starts at 1032, giving ends **7, 1032, 1038**. A fenced case also kept gap ownership local with 32-token overlap. Both reference implementation files match round 9 byte for byte. The unchanged query rule still leaves exact search available. [CommonMark](https://spec.commonmark.org/0.31.2/#setext-headings) · [Hand work](../../scratch/round10-sol/predictions.md)

**Separate inherited issue.** The §12.1 key-offer label path still lacks an assembled-length outcome in the reviewed authority. This matters mainly for unusually long imported labels. [Round 9 review](../../scratch/round9/review.md)

## Runs and limits

All **29** requested `ReferenceOnFStruct` and `ReferenceOnCorpus` tests passed with the hash-matched tokenizer, supplied environment and `nice -n 19`. The material findings from the tools are above. No agents ran. This is realized gate evidence for the two new byte oracles, one fence/window witness, header and model-position probes, and the range comparison. Its null envelope excludes Production classes and the product chunker, live search, `expand`, rebuilds and continuations, ONNX inference and vector equality, deployment or bench history, retrieval quality, and a full Markdown, GFM or Unicode conformance review.

One current reference ran. The comparison used two counting variants on the same packer and 240 seed-9 prefixes, with range-set difference as the measure. An attempted full-file comparison was stopped for size. The full-file supplement used the shortest selected file over the cutoff and showed zero changes both ways. Three headers exercised root drop and suffix selection. Synthetic query and passage inputs bracketed 512, with the passage probe shifted one word after its first counts landed at 511/512. No subject changed. [Suite](../../scratch/round10-sol/suite.log) · [Probes](../../scratch/round10-sol/fixtures.log) · [Sample comparison](../../scratch/round10-sol/effect.log)

The verdicts follow from D4. For reporting and header context I checked hash-bound D1 1.22 and the F-46.3 reading. I searched local ratifications, reviews, Owner Questions 29, semantic history and prior rounds for F-46.3, F-39, span positions and version changes. D-209 resolves the waiting-span names versus counts tension. F-A39-01 was closed by removing person identity. Local reviews record D-208’s comparative-method editorial item F-D207-R3-01. Accepted D2 1.18, D-208 itself and native issue history were unavailable in the export. I found no upstream tension that changes either verdict. [D1 review](UPMS_D1_1_22_Astra_Review.md) · [D-209](UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md)

## Subject SHA-256

| File | SHA-256 |
| --- | --- |
| `scratch/new/amendment-draft10.md` | `ec4aacb4124091b66892e13e44f53caf75cea7445e0c6b153b9528fe1c153a41` |
| `tests/reference_chunker.py` | `36e59e9fd493e141a9c94a0363558da7ff2ba5b5ae66e49aa16347fbb5d6282a` |
| `tests/reference_markdown.py` | `61b7fc330a4640efe0415386f9255ccf7ec2a866907bb9d9c72b63cca4a90f5a` |
| `tests/test_reference_chunker.py` | `fb9342478d5784f3b76c6d48c1ef4e9a488c186cc1f0c8d813e13d98b461a706` |
