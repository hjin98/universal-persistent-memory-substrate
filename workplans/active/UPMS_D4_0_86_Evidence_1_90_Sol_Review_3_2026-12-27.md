# NO-PASS · Third consolidation review

Codex Sol, independent of the Claude author, under SSDP 7.2.1, 27 December 2026. Material findings follow. The repairs require another check.

| Document | SHA-256 |
| --- | --- |
| D4 0.86 | `79a839d7cb6b464d4afba48f41dd3a7f2711bd240b5a39f37a439ec3fc5cf733` |
| Evidence 1.90 | `0cab8e1c8213d4bbb0080e1e7c80c2bd58ceb2db82e91c934e915db0703ae46a` |
| Change map | `3537456661df99e582a055a0f9d903a185320e19b7e1136a32572ec04cf106b7` |

- **F-B74-01 · SERIOUS CHALLENGE · Evidence I-6 (F.C44).** The new citation claims conformance with the amended rule, but the oracle still tests the two-part rule. It can pass a search that exceeds its structure limit. Preserve I-6's scope by replacing “whether UPMS's side of core 6.34 §10.4.2 as amended by Amendments 14 and 16 holds in the running integration” with “check the following tool-mediated requirements in the running integration (core 6.34 §10.4.2)”.
- **F-B74-02 · D4 R-22 (F.C31) and §14.3 (F.C17).** R-22 now attributes the historical broad wording to A19. Replace “a failed or interrupted backup leaves earlier copies intact” with “On each target, a failed or interrupted publication leaves its earlier published copies intact.” In §14.3 replace “None” with A23's “No off-machine recovery established”.
- **F-B74-03 · Both reading rules and D4 §§11.3, 14.2.** A15's approval condition now reads as a gate for the whole specification. Use “Each text approved by Amendment 15 needs its own implementation and acceptance before use.” In §11.3 use “The last safety checks, the protection notices, the incomplete reply and the delivery may finish after the 200 ms projection cap and follow their own limits.” In §14.2 use “Amendment 14 gives earlier clear result rows no new acceptance or conversion rule.”
- **F-B74-04 · Evidence V-16 and D4 §14.4 step 3.** Carry A5's reporting duty: “Keep the old failures as results under the old oracle.” Carry A17's limit after “Keep the restored instance closed and report the block”: “No command ends a restore whose required check remains permanently blocked.”
- **F-B74-05 · Map, “For the owner”.** The earlier disclosures are present. Correct item 23 to match F-B74-03 and add “Your ratification adopts these two specifications. Implementation acceptance, evidence closure and activation follow their own owner records.” Disclose the citation scope corrections and restored duties above.

F-B73-02 and -03 close. The particular §12.6 and W-90 citations in F-B73-01 are repaired. F-B73-01 and -04 remain open for the findings above.

**D2.** The cited rules can move to 1.18. Use “D2 §n means the cited rule in D2 1.18 (D-208).” This covers §2's reference tokens, C, G and X, pruning (§§3, 3.3), phrase positions (§4 item 2), embedding versions (§5 item 4, written §5.4), ordering and totals (§6), admission, budgets and caps (§§7.2–7.4), context cost (§10.7) and footprint (§11). Section 2 as a whole changed Δ, timing and the old envelope definition. In §10.10, 1.18 §7.3 carries the exact rule of 1.13 §7.3. Keep historical attributions. “D2” beside T84 and T112 is a core invariant.

**Coverage.** Screened all 52 citations, 22 limit records and the omissions list. The T169 changes follow D-186 and A16. T177's stronger “used after archive A” wording already governs BK-5. The 6.34 lineage corroborates F.C7 and F.C14 indirectly because standalone core 6.32 was unavailable. Compared the prior and current builds, ratified amendments (A11 choice 1, A27 part A), core and D2 editions. Checked W22's recorded D1/D2 tensions. None drove a finding. Null realized-results envelope. No product or analysis variants.

Build matched all three files. A one-byte mismatch exited 1. Replay through 29 matched both first-review hashes and 680 records (589 exact, 81 prose, 10 frame), 88 overlaps and 259/289 changed lines. Through 30 both review-2 hashes matched with 697 records (592 exact, 95 prose, 10 frame). The input manifest matched. Individual old record hashes and the old map were unavailable. Independently applying all 75 new records reproduced both specifications.
