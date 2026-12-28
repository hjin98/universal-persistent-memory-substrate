# D4 0.86 · Amendment 7, draft 2 · confirmation

27 December 2026 · Reviewer: Claude (Opus 5.6). Author: Codex. The owner votes. Design review only: no product code, database or test was run.

| Input | SHA-256 |
| --- | --- |
| Draft 2 | `350ca1870f9a861dcceff203c0ec3f0992a04fd11faa447a44e6688e1277af5e` |
| Owner page 2 | `c96a23bffcb16b193ef4f6fc07dd16329d1cd1dbff33d9754ae921b1c9b8b686` |

## Verdict: PASS with named words

Put in these two texts. They need no further round.

1. **Point 11, D4 §12.6.** Replace "and the text says how many go and how many stay." with "and the text says how many of those named on the page go and how many stay." Previews and status are delivered in pages, and the program's present counts are per page. Otherwise one builder gives totals and another page counts.
2. **Owner page, point 6.** Replace its last two sentences with "Show replies stopped before sending as possible exposure too. Such a reply alone cannot establish that a decision had a view." The present sentence is too wide: under the draft, a reply stopped after sending began (`aborted`) does satisfy check 4.

## What I confirmed

**Review 1.** All musts and shoulds are met. The author's three partial answers hold:

- F-A7-02: `expand` of a checkpoint already ignores span, chunk and neighbors, and pages the projected text by that text's own offsets.
- F-A7-05: a fence can stop a committed release before its send.
- F-A7-07: a captured turn can rest on lost inputs.

**New words, by reading the source.**

- **1.** Search states absence in one place, in data and text, so the fixed sentence can stand beside it. It is the same for every reader and tells nothing hidden. Saved checkpoints always hold all four lists, also when empty, so a boundary at each omission does not show whether a list has entries.
- **2.** The form of an old value alone decides, before any lookup.
- **6.** True: a release commits before its send, so its record proves neither receipt nor reading.
- **8.** Direct entry has no session and no release ancestry, and its command passes no source revision. The exemption is sound. A corrected direct capture may carry the line without need; that errs on the safe side.
- **11.** Counting only disclosed rows gives no number of hidden records. The role is not in the saved restricted rows today and must be saved for status and receipts.

**Script.** On a private copy it ended with exit 0: 195 anchors (154 earlier, 41 new), each found once. The four output hashes equal those in the folder.

**Evidence.** Each row W-115 to W-128 names a mutant that its oracle can reject, judged by reading.

**Page.** 327 words, plain. Its cost totals equal the sums of the draft's estimates. It names what a yes makes worse in points 1, 2, 8, 9 and 14. With the words above it is true.

## Limits

The line estimates are the author's; I checked only their sums.
