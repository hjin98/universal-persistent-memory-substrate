# UPMS Owner Questions, Set 17: Increments 11a and 11b, `search` and `discover` (28 November 2026)

28 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions and serious challenges, not decisions

This set follows set 16. It routes to the owning domains the serious challenges and owner items raised since Astra's independent round two of 11a (AGENTS.md: a SERIOUS CHALLENGE goes to its owning domain, not patched around). Nothing here is ratified by implementation or by review.

**Status.**

| Item | State |
| --- | --- |
| 11a branch | `upms-increment-11a` (worktree `.dev/wt11a`; not merged) |
| Astra, independent round two of 11a | NO-PASS, F-I11AR2-01 to -05 (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_Astra_Review.md`, 1260eec) |
| Claude rounds ten and eleven (not independent) | NO-PASS each, repaired (`..._Repairs_10_Claude_Review.md` 165f071, `..._Repairs_11_Claude_Review.md` ff5af9d); round-twelve repairs in progress |
| 11b branch | `upms-increment-11b` at `9bbf4ec` (worktree `.dev/wt11b`): `discover` repairs of its third Claude review; the `search`-side items wait for item 6 |
| Next | A Claude round on the round-twelve repairs, the whole suite and every `c11a` mutant, then Astra round three |

## 1. SC-11B-01: `discover`'s similarity sample and hub orientation (D4 §10.7, annex R14 item 1)

Raised by Claude's review of 11b (not independent). D4 §10.7 asks `discover{filters}` for "at most 5 similarity proposals, labeled", and R14 item 1 for a labeled sample of similarity proposals plus hub orientation. A similarity proposal is defined only against a query vector (D4 §10.3 items 4–5), and `discover` carries no query text. X31(n) expects at most 5 labeled proposals.
- **Implementation:** no proposals, stated as `not_evaluated` with reason `no_query_text`; hub orientation is left to `get_overview` (I-211).
- **Question:** revise D4 §10.7 and X31(n) to "no proposals without query text", or define the query-less sample (medoids, a random eligible sample, near-duplicate clusters) and its eligibility under R5; and say whether the hub belongs in `discover`.
- **Recommendation:** revise to "no proposals without query text, stated as not evaluated"; leave the hub to `get_overview`.

## 2. SERIOUS CHALLENGE SC-R10-A: orientation cannot be realized under the current content/envelope split (D4 §10.5, §10.10; D2 §2, §7.3)

Raised by Claude's round ten (not independent), from Astra's F-I11AR2-03 and Claude's F-11B-R3-07.
- **Measured** with the pinned tokenizer: a one-item `search` answer at the index layer is about 1,780 reference tokens of JSON plus 190 of text with one watermark. Astra measured 1,703 with no watermark and 2,144 with three. Orientation's content limit is 1,500 (D2 §7.3's proposed default). Removing every duplicated field (the item's `eligible_at`, which repeats the snapshot; versions repeated per route match and in `processing.by_version`) saves about 275, not enough.
- **The conflict.** D4 §10.10 makes everything outside {status, sizes, bounds, next_calls} content, and §10.5 requires every result field. On that reading no orientation search that finds anything returns an item. D2 §2 instead puts identities, counts, coverage and continuations in the envelope, but that material overflows the envelope's 256 tokens. The authorities cannot be met together for orientation.
- **Now:** such an answer is envelope-only `budget_limited`, and its next call re-issues the plan at recall (item 3).
- **Options:** (a) count only the memory text as `C_ref`, as D2 §2 defines it, and give coverage its own bounded part; (b) raise orientation's content limit; (c) define a smaller orientation answer; (d) accept that orientation searches are answered by re-issue at recall.
- **Recommendation:** (a). It needs a D4 revision (and a D2 note on the bounded coverage part).

## 3. `plan_ref` re-issue and the optional `query_text` (D4 §10.1, §10.10; I-212)

- **What exists.** When no item of a page fits, the next call is `upms_search{plan_ref, page_size: 1}`, at the smallest class whose content limit holds the page, with the measured size. A continuation token (about 170 tokens) does not fit the 256-token envelope beside its fixed fields; a plan reference does. A re-issue names a plan of the same session, may change only its class and page size (and take `min_position` and delivery context), and records a new plan with `reissue_of`. The MCP schema of `upms_search` no longer requires `query_text`, since continuation and re-issue calls carry none.
- **The gap.** D4 §10.1 has no `plan_ref` field and lists `query_text` as required; §10.10's recovery list ("a narrower request, a smaller layer, or escalation") does not name a larger class.
- **Question:** ratify `plan_ref` with these limits and the optional `query_text`, or name another executable recovery.
- **Related observation:** no envelope-only answer can carry a continuation token, so a later window none of whose items fits is obtained by starting over.

## 4. A first group no budget can decide (core §9.5, D4 §16; F-I11AR2-05, R10-2, I-207)

- **What exists.** A budget stop while the first block is evaluated, with more than one group in it, halves the first block and continues at the same place (token `b`); a resumed window keeps the smaller block. A stop in the window's fixed work (eligibility, the coordination population, identifiers) is not halved, since a smaller block costs the same fixed work.
- **What remains.** When the first block is one group that the cap cannot decide, or the fixed work alone exhausts the cap, the window keeps what it found, is budget-limited, names what it kept and trimmed, and offers no continuation. Core §9.5 promises a continuation token; Astra ruled this a contract exception needing ratification. Halving progresses only when the stop's cost falls with the block's size; whole-segment decodes do not.
- **Question:** accept the terminal case as a stated budget limit, or require escalation there (D4 §10.6).

## 5. SERIOUS CHALLENGE SC-R10-B: does the engine cap cover query inference? (D2 §2, §7.3–§7.4, §12; D4 §10.3 item 7, §10.6)

Raised by Claude's round ten (not independent).
- **For:** D2 §7.3–§7.4 cap "elapsed engine time"; D4 §10.3 item 7 caps execution. Astra read these as covering query inference (F-I11AR2-04).
- **Against:** D2 §2 defines `t(π)` as §12's engine component, and §12 lists the engine apart from similarity search and remote inference; D4 §10.6 accounts the query embedding under `T`.
- **Now:** the cap covers inference, but the vector is computed after the exact routes, from what they left, so it never starves them. At orientation (0.2 s) a search whose exact work plus inference exceeds the cap gets no proposals in its window; one proposals-only window follows, and if the cap cuts it too the search ends with similarity unevaluated. Each build, a reassembled one too, runs under the whole cap, so a reassembled search can spend up to four caps. A computed query vector is cached for at most 60 s by text and version (D4 §10.9).
- **Question:** confirm that the engine cap covers inference, and whether it is per build or per request; or exempt inference from it and bound it by `T` and the 1 s foreground limit alone. Latency at the class caps is unmeasured; the bench should measure it.

## 6. Merge 11a's repairs into 11b

11b was built on 11a's `acce18d`. 11a's repairs since then change code 11b also changes (the search deadline, `record_plan`, `ARGUMENTS`, coordination keys). Claude tried `git merge upms-increment-11a` in `.dev/wt11b` and was refused, as merging branches is the owner's decision. **Question:** may Claude merge `upms-increment-11a` into `upms-increment-11b` once 11a converges, resolving the conflicts, and then finish 11b's search-side items (the shared deadline, the search-side `bound`, the `key_unavailable` test, F-11B-R3-04 and -06)?

## 7. Readings proposed since set 16

All recorded in `src/upms/README.md` and proposed for a D4 0.52 note: one engine cap per build covering the inference, computed after the exact routes, a 60 s query-vector cache (I-204); the halving continuation, proposals owed to the next window (token `q`), one proposals-only window, and a page's replay of a cut vector (token `v`) (I-207); readable records whose key the reader cannot read reported as one counted part, with the coordination count a lower bound (I-208); and the re-issue of item 3 (I-212).

## 8. Astra on set 16 §11 (core §7.4)

Astra's round two prefers the **per-entry** reading of core §7.4 for tagged records in shared index structures, keeping processor eligibility and reader-output noninterference, and notes that a later tag-registry change needs invalidation or rebuild of E2 exclusions. SC-I11A-01 (baseline ordering) and SC-I11A-03 (valid-time filters) remain open; SC-I11A-02 (the absence quantifier) remains open on its wording.
