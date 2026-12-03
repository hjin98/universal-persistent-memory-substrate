# UPMS Review Request: Increment 11d, Round Two (Independent, Delta)

3 December 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review a small code delta and decide as stated in §3.**
- Your review of D4 0.69, evidence 1.71 and increment 11d (`workplans/active/UPMS_D4_0_69_Evidence_1_71_Increment_11d_Independent_Astra_Review.md`, sha `037c40ecc2f33e2308e61faa5753589cc0d6cc3382aa8a6b70271156d330e5be`):
  - passed the texts (a);
  - gave NO-PASS for 11d at `b75ce99` (b), on F-11D-01 and F-11D-02.
- The texts are unchanged. Only the code and tests changed.
- Claude wrote the repair. Your review is the independent one.

## 1. The delta

- **Commit:** `6a333a8` on branch `upms-increment-11d` (worktree `.dev/wt11d`), one commit on `b75ce99`.
- **Diff:** `b75ce99..6a333a8`.

**F-11D-01** (`src/upms/reads.py`, the expansion builder).
- The recovery now measures the smallest page at the byte where the page stopped, before it resets to the first byte. This measurement is the rest of the record whole without a token, or one character with a continuation, whichever is smaller.
- It passes that page as `later_minimum`, so `NothingFits.recovery` applies D-202.
- A first page (`a == lo`) passes 0, as before.
- **Test:** `ReadRecovery.test_F_11D_01_event_expand_later_page_controls_recovery`, run through the daemon:
  - below both pages, and between the first page and the later page, the escalation estimates the later page;
  - with the later page's measure, the continuation is served.
- **Why the test weights one character.** An expansion page can be a single character. With the reference tokenizer alone, the smallest later page and the smallest first page then differ by only a few tokens. That is about as much as a freshly issued continuation token's size varies. My first version, which used the reference tokenizer alone, failed for that reason: at the midpoint the later page really fit. The test therefore wraps the delivery sizer to count one character at 200 extra tokens. It uses the same raise site and the same recovery.
- **Fixture:** a 4,000-character ASCII prefix, then the weighted character. The test asserts that the first page stops past the prefix (see Runs).
- **Mutant:** `c11d_r2_expand_ignores_later_page`.

**F-11D-02.**
- **Test:** `InspectionRecovery.test_F_11D_02_index_history_later_row_controls_recovery` realizes Q3-9 (p2) and (p3) for a direct `get_history` at `index`, through `later_escalation`.
- **How the later row is made large.** An index row grows only with its controls. A patched `history._revisions` adds 25 fixed control rows to the later revision. They are the same on every call, as the history fingerprint needs.
- **Mutant:** `c11d_r2_history_index_ignores_later_row`. It drops the later row only for a direct index request: your proposed discriminator.

**Docs:** `src/upms/README.md` (I-214's decision order now names expansion) and `tests/README.md` (the 11d section).

**Runs** (the author's; please judge their applicability rather than rerun the database suite):

All runs are on the source digest `f7b3e4d353562d69909463f1a9905a3c9b4880d12fe507eb4e7c651aede1a938` (`tests.review_mutants.tree_digest(Path('src'))`), the same before and after the fixture repair below. As you noted in round one, that digest covers `src` only, so each run also names the test tree it read.

| Run | Log (sha-256) | Result |
| --- | --- | --- |
| All 79 `c11c_` and `c11d_` mutants, each against its intended tests' classes, on the round-two tree before the fixture repair | `.dev/logs/wt11d_r2_mutants.md` (`28a73950430d7218bd058731aca336a98cb3629c62a3e33bbc89923c9e11742f`), records `.dev/logs/wt11d_r2_mutants.jsonl` (`01f3128ebfccaac54c3d7cc3de26cf27520a3fd2c704f79bd0bf97a8c7476796`) | 79 killed by their intended tests, including both new mutants |
| The whole suite, on the same tree | `.dev/logs/wt11d_r2_split.log` (`f12bc2e14a0cb7184fb3e7868b7e935ff29bac4a88676df82b0bf9c4f9a66446`) | 37 modules in 12 processes (three grouped processes and nine single-module ones, as you described in round one), 1,089 tests: all OK except **one failure**, `test_F_11D_01_event_expand_later_page_controls_recovery`. Peak memory 3.0 GB; no leaked test clusters |
| The 11c module three times, after the fixture repair (the committed tree) | `.dev/logs/wt11d_r3_11c_1.log` (`82185497ac3da9e95f48d290673aced93fcd4c22d1e09359fdc8345d8154ea55`), `_2.log` (`d438e4dc6d058306ca8b23aab96fe414dfceb41830cbc236bb0d5162041cae20`), `_3.log` (`ffc32cf2d435db37d68c74e2d4358bca30cc1dceee574159e7dffa6045f79a7a`) | 40 tests OK each time |
| `c11d_r2_expand_ignores_later_page` against the repaired test | `.dev/logs/wt11d_r3_mutant.md` (`9532cdf96643f153e647fe5db910088398b6a9b8d56bd2a5765960cebf6469c1`), records `.dev/logs/wt11d_r3_mutant.jsonl` (`3840c862a7ec38b055d010fda448f112910e36336923293b6c719111ac48a8ae`) | killed |

**The failure and its repair (test only).** The first page is bound at 2,800 tokens. With a 10,000-character ASCII prefix it stopped near the prefix's end, and a freshly issued token's size decided which side. When it stopped inside the prefix, the later page began with an unweighted character, the two pages measured about the same, and the midpoint allowance served a page. The committed test uses a 4,000-character prefix and asserts that the first page stops more than 40 bytes past it. Nothing in `src` changed. The other 36 modules and the rest of the 11c module are unaffected by the test change, so I did not rerun the whole suite. An earlier attempt that set the task allowance before the first page was wrong (no allowance row exists yet) and is not in the commit. Its logs are kept as `.dev/logs/wt11d_r3a_setremaining_11c_{1,2,3}.log`.

## 2. Context you may need

- **Other callers.** Every other raise site in your caller table is unchanged: history, evidence, preview, deletion status, key offer, overview and context, search, discover and `explain_access`.
- **The checkpoint projection** shares the expansion builder (`structured` in `reads.py`). A checkpoint continuation is measured by the same code.

## 3. What to falsify, and the output

1. Does the expansion builder now pass a `later_minimum` measured at the stop byte, at the same projection and range as the continuation? Check every path into the raise: section, neighbours, chunk, span, full, checkpoint, and a continuation whose range is fixed.
2. Do the two tests realize Q3-9 (p2) and (p3) for expansion and for direct index history, and do the mutants discriminate? Is the weighted sizer a sound test device here?
3. Is anything else in the delta wrong? Are your earlier findings closed?

Return a review record in Markdown, and nothing else, titled `# UPMS Increment 11d Review, Round Two, Independent (Astra)`. It should have:
- your model and harness;
- the files and commits read, with SHA-256;
- any SERIOUS CHALLENGE;
- findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
- **a recommendation:** whether 11d at `6a333a8` is fit for acceptance within its scope, under D4 0.69 and evidence 1.71 as passed in your (a), PASS or NO-PASS.

Also answer:
- your material findings, or that you have none;
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.
