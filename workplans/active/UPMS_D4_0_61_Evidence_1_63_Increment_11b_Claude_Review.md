# UPMS D4 0.61, Evidence 1.63 and Increment 11b (D-196) Review, Claude (Not Independent)

29 November 2026 · review by a Claude subagent (AI, Opus 5.5, same family as the author), recorded by Claude · read-only review record, not independent

**Subject.** The first drafts of D4 0.61 and evidence 1.63, committed at `b3366b9`, and 11b at `25d413d..ecbcf7d` (D-196). No review record bound those drafts. They were rebuilt with the repairs below before any independent review, and the rebuilt texts are what Astra's round five is asked to review.

**Result.** The change maps replay byte for byte. There is no SERIOUS CHALLENGE: the owner ruled the annex reading and recorded its debt. The code realizes §10.7, and the `OwnerD196` test and both mutants discriminate. The reviewer ran no tests, and judged no D1 or D2 authority.

| Finding | Severity | Statement | Disposition |
| --- | --- | --- | --- |
| F1 | Medium | Annex test T159 (annex 6.28, in Slice 1a-core's scope) asks for "labeled similarity samples". R-39 and D-196's debt named only R14 item 1. | Repaired: R-39 and evidence T159 name annex T159 with R14 item 1. The ratification record is frozen, so its debt list is completed here: the annex revision is to state T159's reading too. |
| F2 | Medium | §10.10 gives a structure part only to `search` ("Every other result … `G_ref` = 0"), so "in its structure part" was undefined for `discover`. The code counts the pointer as content. | Repaired: §10.7 says "in its result and its rendering, counted as content as every result other than `search`'s is (§10.10)". The ratification record's phrase was Claude's reading, not the owner's. |
| F3 | Low | SUPP-1 and C-12.4-1 still named `discover` samples. | Repaired in evidence 1.63. |
| F4 | Low | X31(n) pinned `k` 0, which D4 does not state. | Repaired: dropped from the oracle. The test still asserts it. |
| F5 | Low | `tests/README.md` still said X31(n) and C-10.7-3 were unevidenced until SC-11B-01 was answered. | Repaired in wt11b after the whole suite finished. |

**Rebuilt texts.**

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_61.md` | `c7afbd6682f045daf81ee84d2b475ae0d6a65243efd853635b700c31f37eab8c` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_61_Change_History.md` | `fa622808611e38d8556bc164f9fafbea891a3c773a9064736b351ace5da9d639` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_63.md` | `f6b62ce218975a5adf9c6b19e9c161b73ab77e82ed75cb88e8c2ad93192c603e` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_63_Change_History.md` | `8f8b65f2862e2e9b6ee7715bf23563f6f47095305a0bc9326518e69526642b86` |

**The reviewer's envelope.**
- **Examined:**
  - both replays;
  - D4 0.61 §§10.5, 10.7, 10.8, 10.10 and 12.4, R-39 and §25;
  - evidence T159, X31(n), C-10.7-3, SUPP-1 and C-12.4-1;
  - annex R14 and T159;
  - the code diff;
  - the module log's tail and the mutant result.
- **Not examined:**
  - the whole-suite log;
  - the mutant driver;
  - the rest of D4 and the evidence;
  - runtime behavior.
- **No variants** were evaluated.
- **No recorded tensions** against D1 1.22 or D2 1.14 were searched.
