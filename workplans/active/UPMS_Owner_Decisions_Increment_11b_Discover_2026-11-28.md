# UPMS Owner Decisions D-193 and D-194: increment 11b's `discover` questions (28 November 2026)

28 November 2026 · recorded by Claude (AI, Opus 5.5) · the owner's rulings on Owner Questions 20 §1 and §2, with what follows from them

**Inputs.**

| File | SHA-256 |
| --- | --- |
| `UPMS_Owner_Questions_20_2026-11-28.md` | `133564647528ad17a243e430e0f74b03512980acd8b3f4682ca6c2d8889ccc0f` |
| `UPMS_Slice_1a_Core_Increment_11b_Independent_2_Astra_Review.md` | `354117da5569587e22368d4fdf0d8c91d5dd9c2c768600ddeb6c4e64818697ac` |

Claude asked the owner in the Code tab: "How do you rule on OQ20 §1 and §2?" The owner answered **"Ratify as recommended"**. The answer covers §1 and §2 only. Set 20 §3 (SC-11B-01) and §4 (set 19 §3, set 16 §8 and §11) stay open.

**What these decisions do.** They rule on direction. They do not change accepted text: D4 0.58 and evidence 1.60 stay accepted-current (D-191). The D4 0.59 and evidence 1.61 candidates that state them bind only after independent falsification and an owner ratification record that binds them by hash (AGENTS.md). No implementation is accepted by these decisions.

## D-193. `discover` takes `plan_ref`, as `search` does (set 20 §1, F-I11B-01)

**Recommendation ratified:** "ratify, as these items. It is D-187's form, and nothing else fits the envelope whatever the filters are."

**What follows.** D4 §10.7 is to state, from Astra's list in her round two:
- **Arguments.** `plan_ref` names a recorded `discover` plan of the calling session's principal and session. It goes by itself: it is refused beside filters or a continuation token. It may carry `task_ref`, `max_content` and `detail`.
- **Refusal precedence.** `plan_ref` is judged first, before the filters. An absent, malformed, foreign or other-kind plan is refused alike, with `plan_invalid{reason: plan_ref}`.
- **The re-issue.** It counts afresh under current eligibility, at the current snapshot, under a new plan that records `reissue_of`, and starts at the first page.
- **Task attribution.** It goes through the ordinary release path, charged to the call's `task_ref`.
- **The recovery.** When no cell fits, the recovery is `upms_discover{plan_ref, max_content, task_ref}`, with `max_content` the one-cell page's size plus R-36's margin, within the class's limit. The task allowance is judged first, as §10.10 judges it for `search`.
- **Evidence.** Rows C-10.7 and CM-7 cover it.

## D-194. Caller-supplied filters are bounded in size (set 20 §2, R-33)

**Recommendation ratified:** "(a). For example, the echoed filters at most 256 reference tokens, which leaves orientation room for its cells."

**What follows.**
- D4 §10.7 is to bound a `discover` request's filters as `discover` echoes them, that is, their normalized JSON, at 256 reference tokens of the pinned tokenizer (**initial default**). Larger filters are refused with `plan_invalid{reason: filters}`.
- R-33's stated limit for `discover` changes accordingly: filters can no longer put every page over orientation's limit. The summary by scope and kind stays a stated limit (F-11B-R3-05).
- A calling operation that offers a `discover` call on filters it built (a narrowing search's unexplored part, on the merged filters) offers it only when those filters are within the bound. That is Claude's reading of the decision, for Astra's review.
