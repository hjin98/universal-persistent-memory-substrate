# UPMS owner questions, set 29: ratify three small clarifications

**4 December 2026.** Written by Claude (Opus 5.5), under D-147. Nothing here is decided.

## The question

**Do you ratify these two texts?** Astra reviewed them in two rounds and recommends PASS.

| Text | Replaces | File (in `workplans/active/`) | SHA-256 |
| --- | --- | --- | --- |
| D4 specification 0.79 | 0.77 | `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_79.md` | `ab13f7e63ffcba109a285e4f145b245d42468754a8e8ba18effb17e885459ebc` |
| Evidence specification 1.81 | 1.79 | `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_81.md` | `48a8a37539651fa5485e195cd62c938b6b1c731c0dd3dd29f3e1698ac85bb0ec` |

**Recommendation:** ratify.

## What ratifying settles

1. **How text is cut into pieces for similarity search.** The accepted rules left some cases open, such as whether a heading keeps its formatting marks (it does). The new sentences settle them, so the product and its independent yardstick must give the same pieces. The rules serve no one yet: the version of the search that uses them is not in use.
2. **Retrying an interrupted correction or redaction after a restore, when its text is lost.** The retry is refused and changes nothing. If you then drop the entry, UPMS first tells you that the original stays in force.
3. **The study's safeguard against simple tricks.** A program that always answers could never fail it, because about half of the questions had no answer.
   - Such programs are now judged only on questions that have one.
   - The check uses its own conversations, outside the study's 300.
   - **How many questions have no answer also changes.** All of them in the "absence" category, as its name says, and about 30% in each other category. The accepted text asked for at least 10% in each.

It accepts no code, changes no margin or study size that you chose, and merges no branch.

**Reviews:** `UPMS_D4_0_79_Evidence_1_81_Reference_Chunker_Independent_2_Astra_Review.md` (`6b07db9938249c6edb3a232896d5dc71bf62061ce8843c0224f4ad92903fef04`), after round one.
