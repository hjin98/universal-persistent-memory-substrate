# UPMS increment 16c · P93 · Claude review · 27 December 2026

**Verdict: NO-PASS**, for two regressions at one place (F-RP93-01, -02). Codex built P93. SSDP 7.2.1.

## Findings

**F-RP93-01, must. A later overview or context page calls an old view current.** Place: `overview.py`, `build_page`, the branch on `page.snapshot_position`.
- **Case.** After page one the agent fulfils an open commitment that is still to come, then follows the continuation. The page lists it as `open`, with `stale: false` and an "As of" time after the closing act. This holds for L0, L1 and `get_context`. The merged base refused with `hub_projection_changed`.
- **Sentences.** Core §10.5.3: fulfilled lines change at read, or are marked stale. D4 §11.3: `as_of` is the read time of a *current* view.

**F-RP93-02, must. A later page no longer refuses when a cap ends its catch-up.** Same place: `state.cut` is skipped on a continuation.
- **To see it.** `test_hidden_changes`: `test_W75_one_refusal_for_every_cap_and_the_same_call_goes_on` and `test_W75_the_owner_misses_no_cut_build_whichever_way_it_leaves` pass on the base and fail on P93 (7 failures). P93's report omits this module.
- **Sentence.** D4 §11.3: "use one generic incomplete refusal for any projection cap".

**Repair of both**, `scratch/rp93-probes/repair-F-RP93-01.diff`, not applied. Keep the position (§10.9), run the catch-up again, and refuse at its cap or at a later eligible change (net +5 source lines). It corrects `test_p93_hub_pages_keep_the_snapshot`, which asserts the wrong outcome. With it both cases and all of `test_overview` pass. `test_hidden_changes` had 1 failure in 55, in a first-page case of `test_W75_a_cut_at_release_…`. It did not recur in four repeats. The repair leaves first pages as on the base; the cause is not proved.

**F-RP93-03, limit.** A continued history serves a revision corrected after page one as `active`, without the correction. §10.9 allows it, and the page does not claim to be current.

**F-RP93-04, limit.** The text of a `cancelled` deletion now also says that copies may hold "the deleted content", although nothing was deleted. §12.6 asks for the line until `complete`.

## Answers

1. **`discover` holds.** I stopped the count at each of its checks over four real scopes, one empty (118 runs). Every `exact` size was the full count, no `lower_bound` exceeded it, and unreached scopes were `unknown`, `null`. A hidden scope and a hidden record changed no answer at any of 51 stops. `search` shares only the unchanged size form.
2. **Later pages.** History refuses after a tag, redaction, suppression or deletion on its rows. By reading only: evidence pages, a restore, the hour's expiry. A stale first page stays stale, with no read time or consistency token. Its two cuts are two true statements.
3. **Deletion texts hold,** except F-RP93-04. The smallest preview page takes about 415 of 4,000 tokens, the smallest status page about 550.
4. **Frame fit holds.** Entries are small and fixed in form; the token is measured with its page.
5. **F-CJ-07: Codex is right.** `plan` and `processing` are this slice's evaluation records. Migration 38 binds the revisions by trigger at all eight insert places.
6. **F-CJ-06: the wording is not yet true.** `expand` needs a code change, and §18 ties `unsupported_in_slice` to §5.3, so that row needs a word. Deferral is right (D1 Definition 16.10).
7. **Size and tests.** The author's logs show 15 faults killed; all 4,737 anchors are valid. The new oracle in `test_lookup_plans_db` is right: §10.7 requires the stopped scope's lower bound. `test_p93_scope_completion` is mostly mocks; my real-store run agrees.

## Statements

- **Material findings:** F-RP93-01 and -02.
- **Realized results, null envelope.** Probes on base, P93 and a repaired copy; two whole modules on the repaired copy. Not examined: the whole suite, a real restore or hour, Unix sockets, load. I only read the author's runs.
- **Variants.** Three versions of the repair: the first missed F-RP93-02, the second broke two mutant anchors, the third is given. One fault copy of mine (stale mark and hub cut dropped from the token) fell to an existing test.
- **Recorded tensions** on D1 F-46 and Definition 16.10: I searched `SEMANTIC_EVOLUTION.md` and the active records by these names. Found on F-46: SC-16C8C-01 and F-080-01 (D-209), F-A4-14 (D-214), F-B28-01 and -02 (D-228), answered as earlier reports state. On 16.10: none. Not reached: hosted issues and private owner records. No D2 rule was used.
