# UPMS owner endorsement · Gate B scratch use exclusion, disposition r7

21 December 2026 · SSDP 7.2.1 · Product owner decision, recorded by Claude (Opus 5.6)

## Decision

The product owner answered **"Endorse all four"** on 21 December 2026. The question put to them was whether to endorse all four points of disposition r7 §6, or all but point 3. This record binds, by hash:

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r7_2026-12-21.md` | `376ee7c5d33f5437bfc58070e6e7154351c25f6c74335ec19157c46b4cadcbc3` |

It is read with the ratified scratch scope amendment r12 (SHA-256 `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733`), which stays unedited, and its ratification record (SHA-256 `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6`). It resolves SC-R13A-1.

## The four points

| # | Endorsed | Effect on r12 |
|---|---|---|
| 1 | R-1, with X-1, X-2a to X-2d, X-3 and H-1, is the meaning of "the (existing) scratch use exclusion" before the seal | Completes §6.1 |
| 2 | A path below a scratch slot is refused, even when it is a link that leads outside | Stricter on an unenrolled host |
| 3 | A restore may read from a remote whose location cannot be resolved. It is refused only when the remote resolves to scratch. | **Exception to I-1** ("An unresolved possible scratch target holds"). It covers only a remote that the operation does nothing but read. A remote that is written, and every local target, stays under I-1. |
| 4 | E-2a: the service refuses on a scratch link in the first level of its scanned directories, even if the operation would not follow it | Stricter than I-1 |

Point 3 had been decided by Claude under delegated authority before the review. It is now the owner's decision.

## What follows

- Part A of R13 may be built on r7 as an unbound fixture candidate.
- Round A0 (`1c382bd`) is **not bound** by this record. Its accepted repairs, B-2 and B-5 of r7 §8, come first, then its tests and a separate binding decision.
- The rest of r7 (§§3 to 5) is D4 specification and changes by D4 review, as long as the four points hold.

## Review evidence

| Item | Result |
|---|---|
| Dispositions r1 to r3, GPT-6.2 Sol | NO-PASS each |
| r4 | Its review was stopped twice by OpenAI's content filter; no verdict |
| r5, r6 | r5 was rechecked by a Claude agent, not independent |
| r6 and the round A0 code, Gemini Helium (SHA-256 `b3b44c05a3514613e71ecd6cae7a0b02723673fcd0b32a680b1da6c1da767e52`) | PASS with repairs for each, across model families |
| r7 | Makes the repairs to the rule. No reviewer saw r7 itself, and the owner was told so before deciding. |

## Holds that stay

Every hold of the r12 ratification and of the Gate B package stays. H-1 stands before any installed use, and installed `setup` and `open` stay held. This record grants no installed authority.

**Reopen** on any condition of r7 §6, or if a restore is found to write to a remote that it could not resolve.

## Independence

Claude drafted the disposition and wrote the round A0 code. Gemini Helium reviewed both as a different model family. This record is written by Claude at the owner's instruction. It records the owner's decision and accepts nothing on Claude's own authority.
