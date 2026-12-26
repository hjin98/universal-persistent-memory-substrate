# D4 0.85 · Amendment 26, draft 1: a verdict is not a copy

26 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified**; needs independent review and the owner.

## For you

**What changes.** UPMS may use an opened text or its key for at most 60 seconds. The rules do not say whether the bare result "this one opens" counts too. This text says no, so UPMS may check many notes in turn, each within its own 60 seconds, keeping only the results.

**The price.** Results outlive the 60 seconds. They name the sealed item and say whether it was sound, never what it says.

**If you say no,** a whole check must end within 60 seconds. Building and checking an archive of 2,000 large records took 42 s. Larger ones, and large restores, could never finish.

## Text

D4 §15, as Amendment 15 draft 11 has it, bullet "Covered".

- **Old:** "A caller's input has no deadline of its own."
- **New:** "A caller's input has no deadline of its own. A verdict on an opened copy that carries none of its content, bound to the identity and digest of the sealed bytes, is not a derivative."

**Beside core §14.2.** The core ends "every opened copy and uncommitted derivative" at its earliest deadline. The sentence says what is no derivative and renews nothing: each opening, comparison and key keeps its deadline. Reviewer: may D4 say this without the core?

## Evidence 1.89, §4.5, T180, new part after U10

> | U11 Verdicts | Check several units, each in its own attempt, for longer than 60 s in all. List everything kept from one unit to the next. Repeat with other content of the same length. Change the sealed bytes of one unit after its verdict. Let one attempt expire before its verdict | The check completes. What is kept differs only in identities and digests. The verdict does not count for the changed bytes. The expired unit has no verdict, and the check does not pass | A verdict kept with an excerpt; a verdict used for other bytes; a key kept for the next unit |

## Inputs (SHA-256)

- D4 0.85: `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`
- Evidence 1.89: `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`
- Amendment 15 draft 11: `044e9d82ac010bfc9e6be0b7f01a0d2bdba1950b1d45ff81d7dfc229121dc382`
- Core 6.34: `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6`
- Core Amendment 1 (draft 6): `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4`
- Design P55 (SC-P55-01): `2d1205f626acaf35d0c6cfd213bc000c1e4f10501614c104144af8a3277c738c`
