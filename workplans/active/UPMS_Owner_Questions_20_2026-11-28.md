# UPMS Owner Questions, Set 20: increment 11b (28 November 2026)

28 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions, not decisions

You ratified the D-186 package and accepted 11a at `fdf9689` (D-191, D-192). Since then:
- **Claude finished 11b's search-side repairs.** Claude review round four found that the calls `discover` offers drop the task. That is repaired.
- **Astra reviewed 11b for the first time.** Her independent round one recommended **NO-PASS** on three findings, all repaired at `f5386cb`.
- **Astra's round two** (`UPMS_Slice_1a_Core_Increment_11b_Independent_2_Astra_Review.md`, sha `354117da…`) found all three repaired. She still recommends **NO-PASS under the accepted authority**: the repair of F-I11B-01 depends on §1 below. Her one new Low finding, F-I11BR2-01 (refusal order), is repaired at `423fc9f`, with the `reissue_of` provenance and the foreign-session test she asked for.

## 1. Ratify `discover`'s `plan_ref` re-issue? (D4 §10.7, D-187)

- **The defect it repairs (F-I11B-01).** When no cell fits `max_content`, `discover`'s recovery copied the caller's filters into its call. Astra showed that a valid 64-entry filter leaves that call over the 256-token envelope. The envelope then drops the only call, though the page itself fits.
- **The repair.** `discover` takes `plan_ref`, a re-issue of a recorded `discover` plan of the caller's session, by itself, as D-187 ratified for `search`.
  - The recovery is `upms_discover{plan_ref, max_content, task_ref}`, which always fits.
  - The re-issue counts afresh under a new plan and starts at the first page.
  - An absent, foreign or other plan is refused alike (`plan_invalid`, `plan_ref`).
- **The gap.** D4 0.58 §10.7 has no `plan_ref` for `discover`.
- **Question:** ratify it, as a D4 revision, or name another executable recovery.
- **What a D4 revision would state**, from Astra's list:
  - the arguments, ownership, plan kind and refusal precedence (`plan_ref` first, alone);
  - a fresh count under current eligibility, a new plan, starting at the first page;
  - task attribution through the ordinary release path;
  - provenance: the new plan records `reissue_of`, as a `search` re-issue does;
  - the recovery's size (the one-cell page plus the R-36 margin), and evidence rows C-10.7 and CM-7.
- **Measured:** Astra's largest recovery envelope was 188 tokens across six task-reference shapes at their bound. CM-7 is 1,844 and 1,870 tokens against 2,000.
- **Recommendation:** ratify, as these items. It is D-187's form, and nothing else fits the envelope whatever the filters are. Claude would then draft D4 0.59 and evidence 1.61 for Astra's review, and ask her to confirm 11b.

## 2. The size of caller-supplied filters (R-33's reopen condition)

- **What happens.** A `discover` answer echoes its filters. They are bounded only in number: 64 strings per list, of any length. Filters alone can therefore put every page over orientation's 1,500 tokens.
- **What the caller gets.** An envelope-only `budget_limited` answer with no call, since `discover` has one class. That is honest, but nothing can be done with it.
- **The rule this meets.** R-33 says the reading reopens when a `discover` answer overflows its class's limit through its structure.
- **Question:** (a) bound the filters in D4, refusing larger ones as `plan_invalid` with reason `filters`; (b) split `discover`'s answer into content and structure, as D-186 did for `search`; or (c) accept it as a stated limit.
- **Recommendation:** (a). For example, the echoed filters at most 256 reference tokens, which leaves orientation room for its cells.

## 3. SC-11B-01: `discover`'s similarity proposals and hub orientation (repeated from set 17 §1)

- **Not yet ruled.**
  - D4 §10.7 and X31(n) ask for up to 5 similarity proposals.
  - A similarity proposal is defined only against a query vector, and `discover` has no query text.
  - Annex R14 item 1 adds hub orientation.
- **What exists.** No proposals, stated as `not_evaluated` with reason `no_query_text`. Hub orientation is left to `get_overview`.
- **What depends on it.** X31(n) and C-10.7-3 stay unevidenced, so 11b cannot be accepted as meeting them.
- **Question and recommendation:** as in set 17 §1. Revise D4 to "no proposals without query text, stated as not evaluated", and leave the hub to `get_overview`.

## 4. Still open

- **Owner Questions 19 §3.** May Claude repair the other operations' routed recovery defects (C-10.3-22) in their own "recovery fit" increment after 11b?
- **Owner Questions 16 §8:** SC-I11A-01 to -03.
- **Owner Questions 16 §11:** core §7.4 for tagged records in the E2 index.

## 5. For your information: 11b's state

- **Code:**
  - tip `423fc9f` on `upms-increment-11b`;
  - 11a merged at `5583336`;
  - nothing pushed.
- **Runs at `423fc9f`:**
  - affected modules: 471 tests OK;
  - the targeted mutants: 8 of 8 killed by their intended tests;
  - whole suite: 1,036 tests OK in 63 minutes, with no leaked key or backup directories (`.dev/logs/wt11b_a2_unix.log`).
- **Acceptance is not asked yet.** 11b depends on §1 and §3, and on Astra's recommendation.
