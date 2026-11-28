# UPMS Owner Questions, Set 19: the D-186 package and increment 11a (28 November 2026)

28 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions, not decisions

You ruled on sets 17 and 18 (D-186 to D-190, `UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md`). Two Claude reviews and nine independent Astra rounds followed. Astra's round nine recommends **PASS** for both questions below (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_9_Astra_Review.md`, sha `ea4774d7…`). A recommendation is not ratification: only you can ratify.

## 1. Ratify the D-186 package?

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_30.md` (core 6.30) | `2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7` |
| `UPMS_Retrieval_Method_D2_Candidate_1_14.md` (D2 1.14) | `77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_58.md` (D4 0.58) | `e431d4759c71f2a5ad0173a97c78ef51392880375db0d55d6411df643a9f56a7` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_60.md` (evidence 1.60) | `53ba601e5c8a1d73da1053a39e7bc4e6bda79a108ad19e7227b419d35b84bdd2` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` (profile 0.60, unchanged) | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |

What ratification would bind:
- **Core 6.30** gives a response a bounded **structure part** beside its content. That realizes D-186 at D3. It also puts the scope statement in every record read's envelope (D1 F-46.2), and has the work budget bound each build (D-188).
- **D2 1.14** adds `G`, the structure part, to `X` and to the task budget's returned-context component.
- **D4 0.58** realizes D-186 to D-190 and the readings R-27 to R-37.

**Choices that are mine, not yours** (proposed initial defaults):
- **The task charge.** The task allowance is charged with memory text *and* structure, `C + G`. D-186 did not decide this. Astra supports it in principle.
- **Structure limits per response.** Orientation 2,500; recall 6,000; explanation and decision basis 12,000. Each grows by 600 per further scope.
- **A task reference's bound.** At most 32 reference tokens as its JSON string, and 128 characters.
- **The re-issue margin.** 5% plus 32 tokens.

**Question:** ratify the package as listed, or name changes. Ratifying it does not accept 11a: that is question 2.

## 2. Accept increment 11a at `fdf9689`?

- **The runs:**
  - whole suite at `b59509f`, the last code change: 987 tests OK;
  - affected modules: 312 tests OK;
  - 25 of 25 targeted mutants killed;
  - at `fdf9689`, the D-186 and D-187 classes: 19 tests OK.
- **Astra's B recommendation:** PASS within its stated scope.
- **Stated limits accepted with it:**
  - the escalation notice has no `approval_ref` until increment 16 builds `upms approve`;
  - R13-1;
  - the terminal window;
  - other operations over-count their memory text;
  - the per-scope term is unit-tested only;
  - the multi-item one-key-group route is untested.

**Question:** accept 11a, or not yet.

## 3. Pre-existing recovery defects in other operations, routed

These defects predate 11a. Astra found them in rounds seven and eight, and judged routing them outside 11a acceptable. Evidence row C-10.3-22 stays `partial`.
- **Deletion.** `delete_preview`, `delete_confirm`'s fresh preview and `deletion_status` copy their whole arguments into the recovery call. A call over many targets can exceed the envelope.
- **Task attribution.** Event `expand`, the overview's fallback and `explain_access` offer calls without the task reference.

**Question:** may Claude repair them in their own increment, a "recovery fit" follow-up after 11b? Or do you want them scheduled elsewhere?

## 4. The merge and 11b (D-189)

- **The merge is done.** You allowed it once 11a converged (D-189), so Claude merged 11a at `fdf9689` into `upms-increment-11b` as `5583336`. The 11a, 11b and shared modules pass: 311 tests (`.dev/logs/i11b_merge_mod.log`). The whole suite on the merge passes: 1,017 tests OK in 65 minutes (`.dev/logs/wt11b_merge_unix.log`).
- **The conflicts resolved:**
  - `plan_ref` beside 11b's `refines_plan`;
  - a re-issue keeps its narrowing root;
  - 11a's single `key_unavailable` part.
- **Next:** 11b's search-side items, then 11b's own review. Nothing is pushed.

**No question.** This is for your information.

## 5. Still open from earlier sets

- **Owner Questions 16 §8:** SC-I11A-01 to -03.
- **Owner Questions 16 §11:** the reading of core §7.4 for tagged records in the E2 index.

Nothing since has decided them.
