# UPMS Slice 1a-core · search waiting spans · Claude recheck of repair R5

23 December 2026 · SSDP 7.2.1 (no `protocol_version` assigned) · Reviewer: Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code; the reviewer wrote none of it. Claude wrote the D4 text it is judged against and the dispositions, so this is outside review of the code only.

**Subject.** Commit `eec2e18`, compared with `91b5e65`. Judged against D4 0.85 §§9.3 to 9.5, 10.3 to 10.5 and 10.10 with Amendment 1.

## Verdict: PASS

The four findings that R5 had to repair are closed. I found no case, in any tier, where a lost part leaves a note waiting with no work offered. I found four new points, all minor, and none blocks. I advise repairing F-SWSR5-01 before the owner sees the code: it is a small step back that R5 itself makes.

**SERIOUS CHALLENGE:** none.

## State of the old findings

| Finding | State | Evidence I saw |
|---|---|---|
| F-SWSR4-01, notes of a dropped E1 or E2 part are never offered | **Closed** | Random histories, below. With the rewind removed for E1 and E2, for E2 only, or aimed at the end of the part, the new tests fail |
| F-SWSR4-02, two wrong numbers | **Closed for the cases named.** What is left: F-SWSR5-02 and -03 | Key outage in two scopes with two alternatives: evaluated 0 of 4 (before: 4 of 4), unavailable parts 2 (before: 6). Outage in one of two scopes: 2 of 4 (before: 4 of 4) |
| F-SWSR4-03, `parts` left out | **Closed** | Search, discover, unexplored counts and context entries all carry it |
| F-SWSR4-04, rules without a test | **Closed** | All 12 edits have an entry. Each entry's text is found exactly once in the code, and the author's logs show an assertion failure for each. I did not run these 12 again. New gaps: F-SWSR5-04 |
| F-SWSR4-05, recorded limits | The cost of the probe is as stated. The room on the page got worse in one case: F-SWSR5-01 | |

## New findings

**F-SWSR5-01 · Minor, does not block · in a key outage, renderings double the skipped entries, and a recall answer can lose its page.** `search.py`, `_skipped`. Kind: a missing result, new in R5.
- *Cause.* Before, a scope whose E1 did not run gave one entry for each phrasing. Now the code goes on into the rendering route and adds a second entry. An entry also grew by about 8 tokens, from the added `parts` and the span count.
- *Case, run in both versions.* Key outage, eight alternatives, a rendering in every scope. One scope is real; the others are simulated in the entries. The limit grows by 600 for each scope, as in the code.

  | Scopes | Before | R5 | With the trial repair |
  |---:|---|---|---|
  | 1 | 2,580 of 6,000 | 3,362 | 2,651 |
  | 3 | 4,026 of 7,200 | 6,373 | 4,138 |
  | 4 | 4,683 of 7,800 | **no page** | 4,906 |
  | 12 | 10,209 of 12,600 | **no page, no next call** | 10,842 |
  | 20 | 16,165 of 17,400 | **no page, no next call** | 16,707 |

- *What the reader loses.* The coverage and, by reading, any hit that does not need the index key: a search by record identity, or a proposal by meaning. At 4 and 6 scopes the answer offers the explanation class.
- *Rule.* D4 §10.10, and the recorded limit F-SWSR4-05, which this makes worse.
- *How likely.* Low. It needs an outage (or, by reading, the time after a restore until E1 is rebuilt), renderings in at least four scopes, and many alternatives. With fewer alternatives it needs more scopes.
- *Smallest repair, tried.* When E1 did not run, write one entry with all eligible spans of the scope, renderings included, and return, as the old code did. The numbers stay right (0 of 2 evaluated in the case with one rendering), and the parameter `representation` goes away. The new test classes pass with it.

**F-SWSR5-02 · Minor, does not block · on a later window, `unavailable_parts` says `exact` for a part of the search only.** `search.py`, `_memory_result`. Kind: a wrong label on a number.
- *Case, run.* One E1 part with an unreadable note, and a cap that ends the first window after it. Window 1 says 1 `exact`; window 2 says 0 `exact`, while it now says that `evaluated` is unknown. With damage behind the cap, the early windows say 0 `exact` and the last says 1.
- *Old and new.* For E1 and E2 it was so before. For A it is new: R5 counts lost A parts, but only the first window looks at A. So the number falls from 1 to 0 on the next window.
- *Rule.* D4 §10.5. The disposition of R4 says that a number marked `exact` must be true.
- *How likely.* Low: damage and more than 200 matches in one search. The entries of the first window name the part, and the total ends as `unknown` when E1 or E2 is hit.
- *Smallest repair, tried.* State it as `lower_bound` when the window is a continuation or stopped early.

**F-SWSR5-03 · Minor, does not block · `evaluated` becomes unknown on a later window although every span was evaluated.** `search.py`, `_memory_result`. Kind: a known number is withheld. It is honest, not wrong.
- *Cause.* The mark that the continuation carries is set by any reason that is not a cap. It is also set when only coordination records were out of reach. The comment beside the line says that the mark means missed spans; that is not so.
- *Case, run.* All spans evaluated, one (simulated) coordination record, a search with `issue:#4711`. Window 1 states its number; windows 2 and 3 say unknown. Before R5 the last one said 3 of 3 as a lower bound, which was true (run).
- *How likely.* Moderate among searches that have a second window: such a record and an issue number, path or tag in the query are enough. But a second window needs more than 200 matches.
- *Smallest repair.* Carry a mark of its own for missed spans, or correct the comment and record this as a limit.

**F-SWSR5-04 · Minor, does not block · new rules without a test.** The code is right in each case. These single edits pass the three classes of `SkippedCoverage`, `SkippedParts` and `SkippedBoundaries` and all of `test_increment11a_db` (105 tests):
- a wholly skipped route is subtracted twice. Then an outage in one of two scopes gives 0 of 4 instead of 2. The new test cannot see it, because it has one scope and the number is cut off at 0;
- the renderings of a wholly skipped route are not counted (1 of 2 instead of 0);
- unavailable parts of two scopes are counted as one (1 instead of 2);
- the name of the part is left out of the key that counts them;
- the reason `embedding_segment` is not in the list.

Four more pass and matter less: the entry of a skipped E1 route also counts the renderings; one unreadable source is counted once for each item (248 tests, with the three context modules added); the context entries lose `parts` (143 tests); a late stop's entry is written without `parts` (143 tests).

One case with an outage in one of two scopes, one of them with a rendering, would cover the first three.

## Answers to the questions

1. **Old findings.** Above.

2. **The rewind.**
   - *All paths.* I read every place that retires a published part. A purge without a readable body rewinds, in all three tiers. A purge with a readable body keeps the surviving notes. A merge and a rebuild keep them too, or keep retry entries. A rotation replaces everything only after its proof, and a new barrier or append makes that proof invalid. I found no other loss.
   - *Seek point.* It moves only back, to just before the first note of the lost part, and only for parts of the same tier and version. The next append works forward in order, so it does not loop.
   - *E1 and E2 through `discard_pieces`.* No harm found. It also resets the rotation mark for the part's key version. A published part has the old key, and the mark belongs to the new one, so nothing changes. Histories with rotations agree.
   - *One old fault beside this path, not part of the change.* If an E1 part's bytes are damaged, not missing, a deletion that hits it ends in `purge_failed`, and no rebuild is offered. The state is shown, not hidden (§12.7). Run, the same in both versions.

3. **The numbers.**
   - *`unavailable_parts`.* The count by part identity is right within one window: it counted once across phrasings, blocks and scopes in every case I ran. The three added reasons are right too: they are how A names a part whose body, key or content cannot be read. Left over: F-SWSR5-02.
   - *`evaluated`.* Right in the first window in every case I ran. Unknown on a continuation after missed spans is the honest answer, since the cursor does not hold the count. It is wider than needed: F-SWSR5-03.
   - *Spans of an entry.* Right. An E1 entry counts original text, and the rendering entry counts renderings.
   - *By reading, old:* in an E1 part that holds both an unreadable note and one that the query cannot be applied to, the second reason hides the first, and the part is not counted as unavailable.
   - *Discover and context.* They carry `parts` as null. Context drops every other empty field, so `parts` is the one exception there. It costs about 5 tokens for each entry and tells the reader nothing. Discover's entries still have no `spans` or `route`; §10.7 does not ask for them.
   - *Page and room.* A healthy answer grows by about 5 tokens for each entry. The large case is F-SWSR5-01. Page size and order did not change.

4. **New tests.** They fail for the right reason. My three edits to the rewind and one to the list of reasons were rejected by the tests meant for them. Survivors: F-SWSR5-04.

5. **Anything else.** Nothing wrong found. The author's report is right where I checked it, except that it says a continuation reports unknown "after a window that missed work"; see F-SWSR5-03.

## What I ran

Shared host, load 3 to 14, `nice 19`, PostgreSQL over TCP. For some minutes five of my test processes ran instead of the agreed four.
- **Random histories of E1 and E2,** new: notes, appends, merges, rebuilds, lost bodies (published and staged), emptied serving tables, key rotations, and deletions with appends or rebuilds before the purge. After each step I checked that no seek point hides a waiting note. R5: 8 histories (seeds 61 to 68; one of 100 steps, three of 120, four of 200), **none hidden**, all drained to 0. The code before, seeds 61 to 64: hidden notes in **all four**, at 29, 14, 23 and 11 checks. One more R5 history of 30 steps with the previous reviewer's script: none.
- **Histories of A,** previous reviewer's scripts: seeds 31 and 32 of 40 steps, and seed 906 with three histories of 30 steps in each configuration. No hidden note, no wrong number, all drained to 0.
- **Directed cases:** nine for the numbers and two for room, in both versions, and most of them on the trial repair.
- **Single edits:** 13 of mine, 4 rejected and 9 surviving. The three in the rewind ran against the six purge cases of `test_index_rebuild_db`. Those in the counts ran against the three classes and `test_increment11a_db` (105 tests). The context edits ran against `test_increment16c6a_db`, `test_increment11e_db` and `test_increment11b_db` (143 tests). Other modules may catch some of the survivors.
- **Trial repair of F-SWSR5-01 and -02:** my directed cases and the three `Skipped` classes, 24 tests, passed.

## Not examined

- The two modules that the integrator ran, as whole modules; the author's other modules and the author's mutant runs, which I know from the logs only.
- A real restore, a real key service outage, the daemon's worker loop, two workers at once, and processes killed inside a transaction.
- Real answers over more than two scopes, and real coordination records in F-SWSR5-03.
- The items left out by the task: F-CHF1-01 to -03, stale mutant anchors, and F-SWSR4-05 beyond F-SWSR5-01.

## Files

| File | SHA-256 |
|---|---|
| `src/upms/discover.py` | `47087ff2b0950243245375eadbce8b818fc7ab033b9255dd0c216f48c2a44cd3` |
| `src/upms/index_jobs.py` | `c0fda05c5210234340e834af309011a04b2eacab225a6c8ee6548dcd1cce11cd` |
| `src/upms/purge.py` | `862f1b0df80db100f51c915572e9f34acedac6e863eade08f42bb7a74eaead8d` |
| `src/upms/search.py` | `d3c4b64ef8f248183dd656adfb17314b6337efcefd959c5ad4868eb0737c6719` |
| `tests/review_mutants.py` | `c96fb35419732f4132bdc0e549b35ef4f580037672b0192be937dc74b0a08f88` |
| `tests/test_increment11a_db.py` | `93c587021f1b73f7e665ab5408813fe23619665758f0b0accae2a85c90a21d63` |
| `tests/test_increment11b_db.py` | `1d5ebf2b853484f1cc3219ea05a8884cfd6ef0f1709db64b994b512e1e829aae` |
| `tests/test_index_rebuild_db.py` | `54ac64e73d13b9ecb245c82def48ff6c2881d567aa04d01838b8d69946afe8cc` |
| `tests/test_search_waiting_db.py` | `8c5b4ac512ab57932d1a3d54aebe734e61d7e4e3e41f0f52408be58f8a57fdb0` |
| D4 0.85 | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| Amendment 1 | `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820` |
| Author's report R5 | `cbe92a81cb249afb29b4fe36ed5f61c8dcc9774c358051d2fa029171a50bac6d` |

The parent's source files, rebuilt from the diff, have the hashes that the author's report gives for the starting export.

## Disclosures

- **Material findings.** The four above, and the old fault with damaged bytes under question 2. I launched no agents.
- **Realized results.** I produced and reviewed test and random-history results on synthetic stores. No study data and no gate evidence. Null envelope: apart from the findings I found nothing material in what "What I ran" lists. "Not examined" names the rest.
- **Variants.** Three code states: before R5, R5, and one trial repair of mine, the only one I tried. Nothing was selected among repairs. My history script was written once and not tuned; all its histories are reported. In one directed case I corrected the query, and in the room case I corrected the limit for several scopes, after a first run. The single edits are not variants for selection. The author reports three states, and I know no more about earlier ones.
- **Tensions with accepted D1/D2 authority.** The verdict rests on D4. For the waiting numbers it relies on D1 1.22 F-46 item 3 as read by D-209. I searched `history/SEMANTIC_EVOLUTION.md` and the records of this work in `workplans/active/` by keyword. I found no new tension. Known: F-080-01 (asserted by Sol, AI, against the reading of F-46.3; settled by D-209, as the earlier rechecks record). Not reached: Git history, records outside this tree, and a full reading of every record.
