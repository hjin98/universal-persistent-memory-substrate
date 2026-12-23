# NO-PASS · Amendment 1 draft 12

## SERIOUS CHALLENGE

None. The blocker is in the byte example. The chunking and search rules agree with the ratified text at the two changed places.

## Findings by weight

1. **Low · Blocking · The Effect example leaves its line ending open.** “`one ` 256 times and a line end” can end in LF or CRLF under §9.7’s Markdown rules. At the fixed settings the raw count is 257 and the body count is 256 for both. With LF, the old ends are **1019, 1025** and the amended end is **1025**. With CRLF they are **1019, 1026** and **1026**. Coverage must include both bytes of CRLF. CRLF is plausible in imported notes, code and documents. Replace “and a line end” with “followed by one LF (`\n`)”. Round 11’s unbound sample finding is closed by removing the sample claims. [Effect](../../scratch/new/amendment-draft12.md#L67) · [Replay](../../scratch/round12-sol/effect.log)
2. **Closed · Round 11’s CH-1 finding.** “Whose plan binds the amended version 2” excludes an incumbent-version search as the witness. The seeded continuation is presented after the change. Point 1 and §9.3 bar old vectors for the amended plan. The unchanged CH-1 scan-or-report check still applies. The new search reports waiting spans under §§10.4–10.5. A page that fails to reproduce its old window can be refused under §10.3. ORD-1 supplies the precedent for a configured test build under §9.7 item 6. No wording repair is needed here. [Point 7](../../scratch/new/amendment-draft12.md#L62) · [D4 0.85](UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md#93-segment-publication-contract) · [CH-1 and ORD-1](UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md#L430)

**Separate test detail.** A later-window token can pass the negative check without exercising similarity, since §16 serves proposals only in the first window. A first-window next-page token with an observed old-version proposal makes the product test stronger. This can matter when pagination straddles a version change.

## Runs and limits

23 December 2026 · SSDP 7.2.1 · Codex outside review of Claude’s draft. The exact runtime model label was unavailable to verify. The supplied diff matched the file diff. D4 and evidence matched D-209. The three reference hashes matched round 10. I ran the supplied environment at `nice -n 19` with the pinned E5 tokenizer and one Python process. No agents ran. All material findings are above. [D-209](UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md) · [Probe](../../scratch/round12-sol/effect.py)

This is bounded gate evidence. The replay used the exported pre-amendment and current version 2 references on three endings of the round 9 example, six runs in all. LF was the original case. CR and CRLF tested the draft’s wording. I compared token counts and byte ranges and reported all six runs. I made no post-result changes or selections. I reviewed the two changed passages and their authority. I did not rerun the fixed suite or examine live searches, rebuilds, continuations, inference, deployment history, the removed corpus counts or retrieval quality.

I searched owner records, Owner Questions 29, semantic history, prior rounds and review findings for D1 F-46.3 and D2 §§4 item 2 and 5 item 4. I verified D1’s reading against D-209 and D2 1.18 against D-208 in the parent checkout. D-209 settles the earlier names-versus-counts challenge for unprocessed spans. D2’s parallel service clause concerns model or quantization changes. This fixture changes the chunking identity. Astra’s open F-D207-R3-01 concerns comparative-study wording and has no effect here. Native issue history and private discussions were unavailable. [D1 reading](UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_r2_2026-12-22.md) · [Round 11](../../scratch/round11/review.md)

## Subject SHA-256

| File | SHA-256 |
| --- | --- |
| `scratch/new/amendment-draft12.md` | `e8a757e9db4b7da2c7bcdcb0745a314f3b179290d26f9e8963aeaa877299b35c` |
| `tests/reference_chunker.py` | `36e59e9fd493e141a9c94a0363558da7ff2ba5b5ae66e49aa16347fbb5d6282a` |
| `tests/reference_markdown.py` | `61b7fc330a4640efe0415386f9255ccf7ec2a866907bb9d9c72b63cca4a90f5a` |
| `tests/test_reference_chunker.py` | `fb9342478d5784f3b76c6d48c1ef4e9a488c186cc1f0c8d813e13d98b461a706` |
