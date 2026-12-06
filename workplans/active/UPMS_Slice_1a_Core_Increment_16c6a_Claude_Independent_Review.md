# Review of increment 16c-6a (Sol) at 1edb2d3

- **Reviewer:** Claude (Anthropic), Opus 5.5. The code is by GPT-6.2 Sol (OpenAI), so this is a cross-family review. The reviewer is an author of nothing under review.
- **Subject:** branch `upms-increment-16c6a`, `git diff 551e9d0 1edb2d3 -- src` (12 product files, one migration), with `tests/test_increment16c6a_db.py`.
- **Authority:** D4 0.77 (§5.2 release row, §7, §9.2, §10.3 to §10.5, §10.10, §11.1, §12.1, §13.1, §18, §19) and evidence 1.79 (C-9.4-2, C-10.5-4, T163). Both are accepted-current under D-208.
- **Verdict: PASS.** No finding endangers data, authority or a truthful answer. Limits are recorded below.

## Findings

None that block.

## What was attacked and what held

1. **Restriction tags per index entry (A8).** A random differential test over real PostgreSQL (loopback TCP) built a visible world of seven events and one coordination record, ran 40 search chains (20 queries, each with and without a query vector, following every continuation), then added six hidden records and ran the same chains again. The hidden records repeated the visible terms five times (BM25 statistics), carried `und` and Chinese language tags, issue numbers for the E2 route, a term found only in hidden text, and a same-key coordination peer. All were embargoed and all tiers (E1, E2, A) were rebuilt. Every field of the result JSON and every line of the text rendering was compared, after masking plan ids, tokens and release ids. Three seeds (6061, 7, 991): 0 differences in 120 chain pairs, 0 hidden ids in any output. The positive control (two hidden records left visible) produced 201 differences, including counts, `absence` and `authorized_conflict_or_pending_correction_refs`, so the test can see a leak. The E2 change (tag check per body removed, postings filtered to the eligible snapshot spans) holds: a hidden record no longer makes a segment unevaluated.
2. **Absence (A6).** A record put after the last build was found by the E1 delta. Over the E2 route, an unextracted record left `absence` null, as D4 §10.3 item 10 requires. A missing query vector withholds absence (Sol's Q4_4, re-run).
3. **Continuations of items that became unreadable.** An `expand` continuation after an embargo between pages was refused (`not_found_or_unauthorized`). A `get_overview` continuation after an embargo was refused (`hub_projection_changed`). Search is covered by Sol's TOKEN_1 test: the dropped token-scope check is replaced by re-execution under current scopes plus the projection fingerprint.
4. **Release spans.** For search pages and every continuation page (with and without a vector), similarity proposals, exact hits on renderings with their `original_excerpt`, and both pages of a cut `expand`, each recorded span decoded to exactly the bytes shown, on character boundaries, with multi-byte text (é, ü, 後續, 段落). Every excerpt shown had an exact span. History, evidence, context and overview spans are covered by Sol's V7 tests, which pass.
5. **Immutability.** `UPDATE` and `DELETE` on `canonical.release` are held only by `upms_owner`, the table owner; `upms_core`, `upms_worker` and `upms_backup` hold neither.
6. **Search order.** The key is task association, home scope, priority (ties), coordination state, lexical rank, newest, revision: D4 §10.3 item 6 in order. Proposals use task, home scope, score, newest, revision, chunk. The hidden-world test also showed that hidden text does not change order.
7. **Other rules.** `objection_coverage` is null in search and expand, and no text states objection coverage (§10.5). Any non-commit time axis is refused with `valid_time_unavailable` (§10.1). `via` takes the strongest witness; `rendering_insertion` appears only when no other witness exists (C-9.4-2). Every MCP tool description carries the data statement. The tool definitions measure 1,952 reference tokens under configuration 1 and 1,978 under configuration 2, within the 2,000 limit of §19.

## Recorded limits (not blocking)

- **L1. Immutability is by privilege only.** No trigger guards `canonical.release`; the owner role used by migrations can still change a committed row. D4 says "immutable after". A trigger would make this hold for every role.
- **L2. Tool budget is tight.** Configuration 2 is 22 tokens under the 2,000 limit. Any later description change can cross it; the test checks only the listed tools of one configuration.
- **L3. Structured content has no byte spans.** Coordination values, decision fields and rendered checkpoints are shown truncated in places, but get no `released_spans` entry, since they have no byte payload. D4 §5.2 asks for spans "for each item released in part"; this reading is not stated anywhere.
- **L4. Rendering-proposal span arithmetic not exercised.** The prefix, local and suffix split of a similarity proposal on a rendering (`search.py` `_page_texts`) did not occur in the fixtures; only exact rendering hits did.
- **L5. An exact rendering-insertion hit can show an excerpt without the inserted words.** With the insertion 25 words in, the half-size excerpt ended before it. The span is still exact. This predates the increment.
- **L6. Fingerprint omits conflicts.** A same-key conflict appearing between pages is not a projection change, so a later page may show a conflict the first page did not. The peer is eligible, so nothing is leaked.
- **L7. Timing is not examined.** Whether a hidden record changes elapsed time or work-budget events was not tested beyond Sol's T148 test.

## What ran and what did not

- Ran: the reviewer's probes in `review6a/probe6a.py` (A8 differential at three seeds plus a positive control; spans, absence and continuations; rendering spans; overview continuation and task-ref continuation), the MCP budget measurement in `review6a/mcpbudget.py`, and Sol's module `tests.test_increment16c6a_db` (69 tests passed in 220 s). The worktree stayed clean.
- Not run: the full regression suite, Sol's mutants, `get_context` and `discover` under the hidden-world test, history continuations, a restore or backup path, timing side channels. No D1 or D2 tension was searched for, and no judgment relied on one.
- Variants: one subject commit; the differential compared two worlds per seed, at three seeds, with and without a query vector.
