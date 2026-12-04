# UPMS owner questions, set 28: ratify the study's method

**3 December 2026.** Written by Claude (Opus 5.5), under D-147. Nothing here is decided.

## The question

**Do you ratify these five texts?** They write in your choice of the study's rule and size (D-207). Astra reviewed them in three rounds and recommends PASS for each.

| Text | Replaces | File (in `workplans/active/`) | SHA-256 |
| --- | --- | --- | --- |
| D2 retrieval method 1.18 | 1.15 | `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| Evidence specification 1.79 | 1.76 | `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md` | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| D4 specification 0.77 | 0.74 | `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| Retrieval bench plan 1.10 | 1.7 | `UPMS_Retrieval_Bench_Plan_Candidate_1_10.md` | `ce133b97d41969c5d74a8ed496d8f457ad1829174cfd250497d55bb8742956a4` |
| Architecture core 6.34 | 6.32 | `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |

**Recommendation:** ratify.

## What ratifying settles

1. **The study's rule, as you chose it:** at most 5 points worse overall and 20 in any category, with 200 held-out conversations.
2. **A change beyond your choice: a test instead of a range.** The architecture used to ask that UPMS's improvement be shown by a "95% interval excluding zero". It is now shown by the new test. The old interval could not be trusted at this size.
3. **The open challenge SC-D205-R3-01 is answered,** and the suspension of 3 December ends. A study still needs its method checked on simulated data and its realistic chances shown to you before it is frozen. The search benchmark still needs its limits, which you set after development data exists.

## Also included

- Rules for the study's conversations, so questions cannot be answered from fixed phrases or by returning everything about a subject.
- Small corrections that the 11e work found: how your own permissions combine, and what UPMS can say about gaps in a session.

A true loss of up to 20 points in one category can pass, as you chose. Passing does not mean that no category is worse.

It accepts no code and merges no branch.

**Reviews:** `UPMS_D207_Package_Independent_3_Astra_Review.md` (`9af03454c272928b2629fd94700f1f2696b2f2b396e4e9298bec8f6c422b99ac`), after rounds one and two. One leftover phrase in D2 §10.8 is editorial and waits for its next revision (F-D207-R3-01).
