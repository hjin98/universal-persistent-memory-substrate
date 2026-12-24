# D4 0.85 · Amendment 4, draft 1: eight places where a test case and the contract do not meet

24 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified.** It needs a review from another model family and the owner's ratification.

**Changes:**
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (SHA-256 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), §§3.2, 11.2, 14.4, 15 and 19;
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), rows S-7, ENC-1, TE-02, RETRY-1, X27, BK-3, T97, V-10, V-13, X13 (V-64) and the obligations named below.

Both are in force by D-209, with Amendments 1 to 3 (D-210 to D-212), which do not touch these places, except that X27 also covers parts of Amendment 3.

## Why

Increment 16c closes only when every case passes. For ten cases the evidence text asks for something that D4 does not say, or says differently. Tests cannot settle that. Two of the ten need no new text (see "Not changed"). The other eight points follow. Points 2 and 6 change or add a rule; the rest state what the contract already implies, or repair the case.

## Text

**1. A key that a worker holds when a barrier commits (SC-16C7-01).** D4 §15, after the item on index, segment and hub keys, add:

> A barrier clears the caches of `upmsd` before any new release. It does not reach into a running worker. A worker can release nothing. After the barrier no key is leased for work of an older epoch, and nothing that such work produced is published. The worker's copy ends with its job or with its lease, at most 60 s after the unwrap; a worker that still holds it then exits.

This is also a reading of core §14.2, "barrier invalidation before any new release": the rule protects releases, and only `upmsd` serves them. Evidence: in S-7 and ENC-1 (i), "every cache" becomes "every cache of `upmsd`". For a worker the case expects: publication refused after the barrier, no new lease for the old epoch, and no key older than 60 s.

**2. The surviving log at a restore over an existing instance (BK-3 (viii)).** D4 §14.4 step 2, at the end of the item "A surviving local log", add:

> A restore that finds an instance in place asks the owner whether the data directory, or the log in it, was ever put back from a copy. It offers "no", "yes" and "unknown". Only "no" lets the log prove the latest position. The answer is logged with the restore and the log's head. Without a terminal the answer is "unknown".

Today the command takes an existing data directory as proof that the log is the live one. If the whole volume was put back from a backup, a restore could open as proven although later deletions are lost. BK-3 (viii) then runs through `upms restore`: "yes" and "unknown" are unproven, whatever the head.

**3. A hub line with a tagged source (V-13).** D4 §11.2, replace "A line's tags are the union of its sources' tags; it is served only to readers who satisfy them (OV2, T111)." by:

> A line is assembled for each reader from the sources that reader may read. Its tags are the union of those sources' tags (OV2, T111). It shows nothing of a source the reader may not read, and does not say that one exists.

V-13 expects: "A reader lacking `embargo` gets the line that a world without the older source would give, opaque tokens aside, or no line. A reader with it gets both sources and the tag." The mutant stays.

**4. Text for the acknowledgement of a write (V-64).** D4 §19, replace "returns the operation's JSON plus the text rendering of §10.5" by:

> returns the operation's JSON and, when the result carries memory text, the text rendering of §10.5. An acknowledgement without memory text returns its JSON envelope.

C-19-1 takes the same words. V-64 already says this.

**5. Retry of a coordination record (RETRY-1).** `record_coordination` is not an operation of the recovery log, and its acknowledgement carries no memory content (§§13.1, 14.1). So:
- (c) for `record_coordination`: "committed at or before the restored cut, the retry returns the original outcome and identities. Committed after the cut, the record is gone with its result: the retry is a new request, and the coverage line names the interval." The variant with a missing result record applies to `delete_confirm` only.
- (e) for `record_coordination`: "the size-only accounting entry fails to commit (`account.before_commit`): the caller gets `release_unavailable`, the stored outcome and identities are unchanged, and a normal retry returns them. The allowance branch does not apply, because the acknowledgement charges no content."

**6. The volume of the simulated year (T97).** The core gives an envelope of 100,000 live event revisions and says that the growth rate is measured by T97. No text gives a rate. T97 then reads: "Twelve simulated months that bring the store to the core's envelope: 100,000 event revisions, spread evenly, with the deletions, corrections, redactions, burst and rebuilds of profile §3.7. This is a test load, not a forecast."

**7. A span that has no vector yet (X27).** Replace "the unpublished span is found through the A delta" by: "a span not yet embedded is named as waiting (D4 §10.4); the exact routes find it through their delta; a span that has a vector but no published part is found through the A delta". The rest of X27 stays.

**8. Three words.**
- V-10: "assert byte ranges and scripts [Hans][Latn][Hans]. Each span's tag follows §8.3, and the middle span is never tagged Chinese." A name such as "Kubernetes" is too short for a sure language, and §8.3 then gives `und`.
- TE-02: "Copy" means any place that repeats an item: a hub line, a checkpoint's retrieval, a page, a stored result returned on a retry, an archive and its restore.
- TE-02: "withholds the item" means: when the bound cannot hold an item's text together with its kind and status, the item is left out and counted as omitted.

## Not changed

- **ENC-1 (h) and X31 (i), looking up a coordination key.** D4 §9.2 lists coordination keys among what E2 holds for exact lookup, and both cases ask for it. The code answers "unevaluated" instead (reading I-208). That is a gap in the code, to be built, not a question of text.
- **BK-3, the nonlocal processor,** is not settled here.
- The migration contract, the readings under which 17 cases count, and the full-size runs are not part of this amendment.

## Effect

- **Product.** Point 2 needs a question in `upms restore`. Points 1 and 3 to 8 are meant to need no product change; tests must show that.
- **Safety.** Point 1 accepts that a key stays in a worker's memory for up to 60 s after a deletion. Point 3 accepts that two readers can see the same line with different sources.
- **Upstream.** Point 1 reads core §14.2 and point 3 reads core OV2 ("Per-reader assembly"). If a reviewer finds that either narrows the core, it goes to D3 first.

## What would reopen it

A worker that can release content; a line that shows a trace of a hidden source; an accepted rate for the pilot workload.
