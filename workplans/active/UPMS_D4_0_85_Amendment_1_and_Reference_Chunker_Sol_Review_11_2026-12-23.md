# NO-PASS · Amendment 1 draft 11

## SERIOUS CHALLENGE

**Round 10’s challenge is closed.** Point 1 now says “After all cutting” and applies the 512-position limit to “each passage.” A 600-word rendering took 605 positions whole and 261, 261 and 157 after §9.4 windowing. Each of those windows can be embedded. For a skipped passage, §10.5 reports the affected eligible spans of the served version. The model guard admitted 512 positions to stub inference and refused 513 before inference. No new serious challenge was established. [Draft 11](../../scratch/new/amendment-draft11.md#L27) · [Probe](../../scratch/round11-sol/probes.log)

## Findings by weight

1. **Medium · CH-1 still leaves the new search’s embedding identity open.** “A new search” run “while the new version is built” can use serving configuration 1 under §§9.5 and 9.7 item 6. That search must ignore the old version 2 artifacts even if an amended-version-2 plan would wrongly use them. The draft does fix the empty-fixture problem by requiring a published segment, a delta entry and a live continuation. Finish the round 10 repair by binding the new search to amended version 2 in the fixture and presenting the seeded continuation after the identity change. Check that neither path uses the old vectors and that the new search scans under its own version or reports the gap under §9.3. This matters at changeover with prebuilt artifacts. [Point 7](../../scratch/new/amendment-draft11.md#L62) · [Round 10](../../scratch/round10/review.md#findings-by-weight)
2. **Medium · The Effect sample is still unbound in the amendment.** “The first 60,000 characters” fixes the cut. The author’s output contains 74 changed-file rows, and the replay on 240 hash-matched export inputs gives 72. The draft cites neither input set. The author’s result list omits unchanged files and caps displayed names at 60 characters. The smallest repair is to cite the export manifest and replay, and use that result alone unless the original 240 inputs can also be bound. Name the measure as a difference between sets of byte ranges with raw versus body token counts. The cut matters for ordinary long project documents, including 42 export inputs. Neither count measures retrieval quality. [Effect](../../scratch/new/amendment-draft11.md#L67) · [Author script](../../scratch/new/diff.py) · [Export input manifest](../../scratch/round10-sol/sample.tsv) · [Replay](../../scratch/round11-sol/sample-replay.log)

**The header finding is closed.** Point 5’s “or of all its tokens if it has fewer” supplies the missing candidates in source order. With `captured_turn`, a 42-token heading gives a 49-token full header. The first fitting suffix keeps 41 words and gives a 48-token header, including the original leading space in the suffix. No repair is needed. [Point 5](../../scratch/new/amendment-draft11.md#L56) · [Probe](../../scratch/round11-sol/probes.log)

**Separate, inherited.** §12.1’s key-offer path still leaves the outcome for an oversized assembled label open. This is most plausible with unusually long imported labels. It did not affect the verdict. [Round 10](../../scratch/round10/review.md#L18)

## Runs and limits

SSDP 7.2.1 · 23 December 2026 · Codex outside review of Claude’s draft. The actual diff matches the supplied diff, and the accepted D4 and evidence files match D-209. All three reference hashes match round 10. I used the requested environment and `nice -n 19`. No agents ran. The material findings from all checks are above. [D-209](UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md)

This is bounded gate evidence from the tokenizer probes, guard probe and export replay. I used two counting variants from the author’s comparison on the same 240 round 10 seed-9 prefixes, with byte-range set inequality as the criterion. I checked whole and windowed assembly for one rendering, two guard inputs, four plain headings and 3,072 Unicode heading inputs for source-offset order. I selected no new implementation or corpus. The original author inventory and any earlier trial history were unavailable. I did not rerun the frozen suite or examine live search, rebuilds, continuation replay, model inference or vector equality, deployment and bench history, or retrieval quality.

I searched local owner records, reviews, Owner Questions 29, semantic history and prior rounds for D1 1.22 F-39/F-46.3 and D2 1.18 §§4.2 and 5.4, including predecessor findings. I verified D2 against D-208 from the parent checkout. D-209 settles the waiting-span counts and names tension. Astra’s F-A39-01 on speaker identity was addressed in D4 0.40. Astra’s F-D207-R3-01 remains open in D2 §10.8 under D-208 and concerns comparative-study wording outside this test. Native issue history and private discussions were unavailable from the export. I found no recorded upstream tension that changes the D4 verdict. [D1 review](UPMS_D1_1_22_Astra_Review.md) · [D4 0.79 review](UPMS_D4_0_79_Evidence_1_81_Reference_Chunker_Independent_2_Astra_Review.md)

## Subject SHA-256

| File | SHA-256 |
| --- | --- |
| `scratch/new/amendment-draft11.md` | `f4a4aaa56613852674bd62e5bf0a70a972a3ce709ab9bc61a958ecb7623c2352` |
| `tests/reference_chunker.py` | `36e59e9fd493e141a9c94a0363558da7ff2ba5b5ae66e49aa16347fbb5d6282a` |
| `tests/reference_markdown.py` | `61b7fc330a4640efe0415386f9255ccf7ec2a866907bb9d9c72b63cca4a90f5a` |
| `tests/test_reference_chunker.py` | `fb9342478d5784f3b76c6d48c1ef4e9a488c186cc1f0c8d813e13d98b461a706` |
