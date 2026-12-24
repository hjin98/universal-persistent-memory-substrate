# D4 0.85 · Amendment 6, draft 1: open readings of the test cases

24 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified.** It needs a review by another model family and the owner's ratification.

**Changes:**
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (SHA-256 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), §§5.1, 5.2, 10.8, 10.10 and 11.1;
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), BK-2, W-23, V-3, V-60, CM-1, CM-6, Q4-1 and Q4-5.

Both are in force by D-209, with Amendments 1 to 5 (D-210 to D-212, D-214, D-215).

## Why

Seventeen cases count as passed only under a reading that an implementer chose. Six of them are answered by ratified text (T55, T143, CAP-1, F1-man, T04, V-60) and three only need their text to be followed (T36, T46, W-18); both groups are listed at the end. The others need a sentence in the contract or a repair of the case. The grounds are the accepted texts, not what the product does.

## Text

**1. Reads whose content limit no text names (T17, CM-1).** D4 §10.10, "a key offer and a preview count as recall" becomes:

> a key offer, a preview, `expand`, `get_evidence`, `get_history` and `deletion_status` count as recall

*Why:* D4 names a class for the two nearest relatives and is silent on these four. The smaller of the two limits protects the reader's context; what does not fit follows on further pages, so nothing is lost.

**2. An answer without content (CM-1, CM-6).** D4 §10.8, after "the envelope states the layer served", add:

> An answer that releases no content states no layer (`null`).

CM-1 and CM-6 follow: "its served `detail` equals the layer that §10.8 requires, and is `null` where no content is released".

*Why:* nothing was served. A named layer could suggest that content was sent.

**3. Unknown event time, and "recent" (V-3).** D4 §5.1, after the sentence on observed time, add:

> With precision `unknown` no observed time is stored: `observed_at` is `null`. No value stands in for it.

In the field list of §5.2, `observed_at` becomes `observed_at?`. In §11.1, "recent events with attribution" becomes "recent events with attribution, recent by commit time; the observed time and its precision are shown where known". V-3 expects `null` for the event observed at an unknown time.

*Why:* any stored value would invent a time. If "recent" followed the observed time, an event with an unknown or old time would never appear.

**4. A query in two languages (W-23).** The change cell reads:

> X16: the query "部署" with the alternative "deployment" matches the zh-only and the en-only span, each analyzed in the languages that its own text is tagged with. The single text "部署 deployment" is analyzed in both languages and matches neither of the two spans in the exact and lexical routes, since §10.3 asks for all words of a text in one span; a similarity suggestion is allowed and is labeled as such. Mutants: first language only; the words of one text matched across two spans.

*Why:* the case contradicts D4 §10.3 ("must all occur in one span"), which came later and explicitly (D-205).

*Known limit:* text is divided where the script changes. A note that reads exactly "部署 deployment" is therefore no exact match for that text. The retrieval bench should measure how much this costs; it is a question for D2, not for this amendment.

**5. The stalled upload (BK-2).** "Stall an upload for 10 min while capturing at 1 event/s" is kept, and its latency target gets a number:

> each capture is acknowledged within 2 s

It runs once in real time for the closure of the increment. A shorter run with a moved clock may stay as an ordinary regression and does not count for the case.

*Why:* evidence §1 allows a test clock only for due dates, rotation and the 7-day overlay. No accepted text gives the target. The profile's probe P-10 uses 2 s for the acknowledgement of a capture; that probe concerns the mode with the replica, so the number is proposed here, not derived.

**6. States that no command can produce (Q4-1, Q4-5).** Add to both:

> The withdrawal of the right (Q4-1) may be written into the test's database directly. In Q4-5 the detection that D4 §8.3 runs after the review of a closed scope serves as the second run. The decision under test is made by the product's own code.

*Why:* no command can withdraw a right in that gap, and D4 has no command that runs detection again. Operations made only for a test would add an attack surface and prove nothing more.

**7. Size of a sent answer (V-60).** "each send-owner write ≤ its content bound plus 256" becomes "each send-owner write ≤ its content bound plus 256, and for `search` plus the bound of its structure part (D4 §10.10)".

## Not changed, only to be followed

| Case | What the text asks and what is still owed |
| --- | --- |
| T36, T46 | The reference applies the whole projection of D4 §11, not commitments only. The test must be extended |
| W-18 | The growth to the reserve boundary comes from captures, indexing and maintenance. An empty file may stand for the first 8 GiB, since §16 counts the measured size; it may not jump to the boundary. The test must be repaired |
| T55, T143, CAP-1, F1-man, T04 | Answered by D4 §12.1; D4 §§10.4 and 16; D4 §§10.4 and 16; D4 §§8.1 and 9.2; core 6.34 T04 with D4 §14.4 |

## Effect

- **Product.** None intended. Points 1 to 3 state what the product does today; each stands on the reason given with it.
- **Tests.** W-23 is rewritten; BK-2 gets one run of ten minutes; T36, T46 and W-18 are extended.
- **Upstream.** Nothing is narrowed. D2's limits stay proposed defaults until they are calibrated.

## What would reopen it

A calibration of D2 §7.3 that names other limits; a bench result that shows a material loss for queries in two languages; a command that withdraws rights or runs detection again.
