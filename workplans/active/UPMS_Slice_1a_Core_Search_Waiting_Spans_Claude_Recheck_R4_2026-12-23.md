# UPMS Slice 1a-core · search waiting spans · Claude recheck of repair R4

23 December 2026 · SSDP 7.2.1 (no `protocol_version` assigned) · Reviewer: Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code; the reviewer wrote none of it. Claude wrote the D4 text it is judged against and the dispositions, so this is outside review of the code only.

**Subject.** Commit `6395c67`, compared with `16516db`. Judged against D4 0.85 §§9.3 to 9.5, 10.3 to 10.5, 10.10 and 12.7, evidence 1.89, both with Amendment 1, and the reading of F-46.3 recorded with D-209.

| File | SHA-256 |
|---|---|
| `src/upms/e2.py` | `6016bfd4c218a722bd8344b440d6ab9cc98b2f0db5d1eac310e3df3a3245d9b9` |
| `src/upms/index.py` | `d5882bb009881adbee950dcec23ac78e29c38b8fab5e85002d8c44ad8e1aedab` |
| `src/upms/index_jobs.py` | `57a2f02a9fabb6ef37e5acecde37b0a35cd1cc50428617b3f12264769deffca8` |
| `src/upms/purge.py` | `c896630ed81e56b85e3426d24cafefbe918b29559cca65d13db853db64ba4c33` |
| `src/upms/search.py` | `d66564686e8eb8e7e1e1fdb726a183881e164514226cbb3ee7512777df6fde19` |
| `tests/review_mutants.py` (after the merge) | `fd1ce4faf9a6922d6ef4c2c8824722c2859af51ed69c791567e88711a2b1864e` |
| `tests/test_increment11a_db.py` | `0fb3da3e6fcd780b32f0f6a020cd3568507a37817d29d9b70221c8bba25b6918` |
| `tests/test_index_rebuild_db.py` | `664c3fac72f6f56ea6d83c66508e224b16346ec3c9591f67ce7b904a7e35a238` |
| `tests/test_search_waiting_db.py` | `6afc340412ce4d681dbb4f061aee6ac9fb5a042ad6889b187b3f6f7d5b964da4` |
| D4 0.85 (as ratified) | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| Evidence 1.89 (as ratified) | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| Amendment 1 | `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820` |
| Author's report R4 | `49107d12f7e2d1973b4eb51a1f9528d95ff65d3c70d332517babd3ddfbe6c851` |

## Verdict: NO-PASS, for one finding

What R4 set out to repair in the vector tier A is repaired. I found no case in which A strands a note, and the page stays usable when many parts cannot be read.

One finding blocks. **F-SWSR4-01:** the same fault is still open in the two exact tiers, E1 and E2. When a purge drops an E1 or E2 part that has lost its body, the other notes of that part can wait for ever, and no work is offered. In E2 this means that a search by issue number, tag or declared term does not find them.

R4 did not make this fault; the code before has it too. It is rare. The repair is one more statement in `purge.py`. I tried it, and the failing cases then pass.

## SERIOUS CHALLENGE

None. D4 §9.3 speaks of "the indexer" and does not limit its rule to one tier. The code can meet it.

## State of the old findings

| Finding | State | Evidence I saw |
|---|---|---|
| F-SWSR3-01, spans of a dropped A part are never offered | **Closed for A.** The same rule fails in E1 and E2: F-SWSR4-01 | Losses of the first, last, two, or all of four parts past the cut, and two parts that share one record's position: all heal to 0, both configurations. In my narrow random histories the code before R4 hides spans in 4 of 6, and R4 in none |
| F-SWSR3-02, unreadable parts leave no room | **Closed** | One entry for each route, scope, kind and reason. Sizes under "Room on the page" |
| F-SWSR3-03, a healthy vector is dropped with a damaged record's tail | **Rightly a recorded limit** | Run in both configurations. See question 7 |
| F-SWSR3-04, guards without a test | **Closed as asked.** New gaps: F-SWSR4-04 | The 12 surviving edits now have entries. I read their tests and the author's logs, and did not run these entries again |
| F-SWSR3-05, recorded limits | **As stated.** The double `work_budget` entry is gone | By reading, and `test_many_a_parts` |
| F-SWSR3-06, the same in the exact routes | **Closed** | E1 and E2 rows are grouped too, and a span missed by several phrasings is subtracted once |

## Blocking finding

**F-SWSR4-01 · Major · notes of a dropped E1 or E2 part are never offered for work.** `purge.py`, `_rewrite`, the branch `if old is None` after the A branch. Rule: D4 §9.3 (the indexer publishes before the delta is older than 60 s) and §9.5 (every serving structure can be rebuilt).

- *Cause.* That branch retires the part and writes nothing in its place. The parts that stay keep their seek points. `_missing` uses the seek point for all three tiers, but the rewind of R4 is only for A. The author's report says that the loss paths that retire live parts without replacement use the rewind. For E1 and E2 that is not so.
- *Case, run, E1 and E2.* One part holds a private note and a healthy note. The private note is deleted. A later note is appended under the new barrier. The part's body is lost before the purge runs. Before the purge a rebuild is offered. The purge then retires the part, which was the only damaged one. Now nothing is offered, and the healthy note stays in the delta. The code before R4 fails in the same way.
- *Second form, run, E1 and E2.* The serving tables are empty, as after a restore, and the scope has one part. A deletion, a new note and the purge follow. All older notes of the part are stranded: two in E1, four in E2.
- *Result in E1.* Exact answers stay right, because the delta is read from the text. The answer says "indexing: 1" for ever.
- *Result in E2.* The delta of E2 is not evaluated at query time (§10.3 step 10). In the second form a search for `issue:#7002` does not find the note that holds it. The total says `unknown`, and the scope can state no absence for such a query. So it is honest, but the match is missing.
- *Random histories of E1 and E2 (3 seeds, 120 steps).* Spans were hidden at some step in all three. In the same three histories the trial repair hides none.
- *What ends it.* A new barrier in the scope, or a rebuild that a person asks for.
- *How likely.* Low. It needs a lost body, a deletion that hits that part, a note indexed between the deletion's barrier and the purge, and no other damaged part in the tier. If other parts are damaged too, the offered rebuild heals everything. Restore itself purges before it serves (§14.4), so only a deletion made after the restore and before the first rebuild counts.
- *Smallest repair, tried.* In that branch, move the seek points of the scope's published parts of the same tier back to the first position of the retired part, as `rewind_a_scan` does for A. Both forms, both tiers and the random histories then pass. `test_deletion`, `test_increment10b_db` and `test_index_rebuild_db` pass too (123 tests). Add one test for each tier.
- *Why it blocks.* It is the fault of F-SWSR3-01 with the same end: the indexer stops, and nothing says so. In E2 an exact match is not found, which is worse than a missing proposal. "Indexing" is one of the two waiting-span numbers of D-209.

## Findings that do not block

**F-SWSR4-02 · Minor · two numbers in the coverage can be wrong.** I ran both on the code before R4 too, and they were wrong there as well. R4 changed the lines that make them.
- *`availability.unavailable_parts` counts one part once for each phrasing.* Case, run: one E1 part with one unreadable note. With no alternatives it says 1, with two alternatives 3, with eight alternatives 9, each time `exact`. By the code, the author's E2 fixture gives 160 for 80 parts. *Repair:* count distinct part identities over all routes, as is done for the spans.
- *`execution.evaluated` ignores a tier that did not run at all.* Case, run: the index key is not available, so the only exact route evaluates nothing. The answer says evaluated 3 of 3, `lower_bound`. The same happens with an unbuilt E2 (6 of 6). A lower bound of 3 is false when the truth is 0. The skipped entry and the total (`unknown`) are right, so the reader is warned. *Repair:* subtract the eligible spans of such a route too, or state the number as unknown.
- *How likely:* the first with every unreadable note and an alternative; the second in every key outage and after every restore, until the rebuild.

**F-SWSR4-03 · Minor · the new field `parts` is left out where it does not apply.** D4 §10.5: every field present, `null` where empty. Case, run: an answer with an unbuilt E2 has entries without `parts` beside an A entry with it. The code sets `records`, `chunks` and `candidates` to `null` a few lines below, but not `parts`. No reader in the tree fails on it. *Repair:* one `setdefault`, and the same field in the entries that `discover.py` prepares.

**F-SWSR4-04 · Minor · rules without a test.** The code is right in each case.
- *Where the rewind goes.* Three edits pass the tests for losses in `test_index_rebuild_db`: `>=` becomes `>` in the rewind; the rebuild rewinds to the lost part's last position; the purge rewinds to the last position. Each one strands notes in a directed case of mine. The tests miss this because the note they look for is the last or only one of the lost part.
- *Counts and names.* See Mutants.

**F-SWSR4-05 · recorded limits.**
- *Cost of a rewound seek point.* Table under question 2.
- *Room on the page.* Entries still grow as scopes × phrasings. Table under question 4.

## Answers to the review questions

1. **Old findings.** Above.

2. **The rewind in A.** Right in every path I could reach.
   - *Paths.* A purge and a rebuild rewind. Merge, append and an ordinary purge rewrite lose no covered span, so they need none. A rewritten part has no seek point, which is safe.
   - *Forward or skipping.* It only changes points at or after the first lost position, and the new point lies before every span at that position. My check after each step saw no point move forward.
   - *Crash.* The rewind is in the same transaction as the retirement.
   - *Work in flight.* A rewind always goes with a dropped part. A build that began earlier then fails its catalog check and starts again. Staged parts are not rewound; their proof uses the ranges, not the seek point.
   - *Two versions.* Only the version that lost a part is moved. Run.
   - *Loops.* None found. A probe that finds nothing writes nothing.
   - *Cost.* A healthy store pays nothing more. One probe that finds nothing, on synthetic catalogs and a loaded host:

     | Spans | Parts | Healthy | Rewound to the start |
     |---:|---:|---:|---:|
     | 5,000 | 21 | 6 ms | 39 ms |
     | 20,000 | 80 | 6 ms | 111 ms |
     | 60,000 | 236 | 6 ms | 532 ms |

     For 120,000 spans I expect one to three seconds. This is an estimate. The probe repeats at each scheduling pass until the next note is published. By reading, a quiet scope pays the same after every deletion today, so it is not a new kind of cost.

3. **Purge.** For A, all keys of the dropped parts end as `destroyed`, with empty wrapped keys. Run for a damaged first part with its tail, and with all serving tables empty. The branch that went away could no longer be reached for A. E1 and E2 parts have no keys of their own. The remaining branch has F-SWSR4-01.

4. **The grouped report.**
   - *Counts.* Parts and spans within one entry are distinct. The one wrong part total and the one wrong span total are in F-SWSR4-02.
   - *Lost reasons.* None. Scope and reason stay in the key. A stop in the middle of a block now also names the later blocks, which was missing before.
   - *Readers.* `overview` reads only the reasons, and the context route passes the entries on. MCP, daemon and delivery do not read the fields.
   - *Room on the page.* One entry costs about 80 to 100 reference tokens. Scopes and entries were simulated in a real answer, six matches, page size 5:

     | Scopes | E1 entries per scope | A entries per scope | Recall | Explanation |
     |---:|---:|---:|---|---|
     | 1 | 0 | 3 | 5 items | 5 items |
     | 1 | 18 | 3 | 2 items | 5 items |
     | 12 | 0 | 3 | 5 items | 5 items |
     | 12 | 0 | 5 | 2 items | 5 items |
     | 40 | 0 | 3 | 4 items | 5 items |
     | 12 | 9 | 1 | no page, no next call | 1 item |

   - *When it does not fit,* the answer is the envelope alone and names a larger class if one holds the page with its margin. In the last row explanation holds the page but not the margin of §10.10, so nothing is offered. This needs an unreadable note in each of 12 scopes and eight alternatives. The number of entries there is the same as before R4. I treat it as a limit.

5. **The merge with the chunker round.** I found no conflict in meaning. The rewind compares the identity as text, so it also works for an identity that the code no longer knows. Skipped passages are written again when their note is embedded again. R4 makes none of F-CHR2-01 to -03 worse: the failure of F-CHR2-01 comes before any rewind, and a damaged part of an old identity is dropped without being read. This answer is by reading.

6. **Tests.** None of the three changed fixtures is weaker. They passed `None` for a part; they now pass a part with its own identity, and the assertions are the same. The ledger case is stricter, since it now charges compile time. Gaps: F-SWSR4-04.

7. **F-SWSR3-03 as a limit.** The wording is right. The owner should also know three things, all run in both configurations. The exact search still finds the note. Only the search by meaning loses it, and the answer counts it as waiting. Once the failure ends, one append brings the vector back.

8. **The ratified text.** I found no contradiction in the sections named above.

## Tests

Shared host, load 6 to 19, `nice 19`, PostgreSQL over TCP. For short times seven of my test processes ran instead of the agreed six.

- **Directed cases,** on R4 and where useful on the code before and the trial repair: those named above.
- **Random histories with a full reference** (the R3 harness, with more losses around the cut, deletions with a loss before the purge, and appends of the other version): 40 histories, seeds 901 to 905, both configurations. 6,724 scope entries, 1,240 vector checks, 491 losses. No wrong number, no wrong vector set, all drained to 0. 107 numbers were `unknown`, all with an injected fault. After each step I also checked that no seek point hides a waiting span.
- **How far these can see.** The code before R4 also passed 8 of these histories (seed 901). So they do not prove the rewind. I wrote a second, narrower set for that.
- **Narrow histories of A:** six seeds of 40 steps (21 to 26). The code before R4 hides spans in four of six; R4 in none. Eight seeds of 120 steps with fewer directed losses (11 to 18) found nothing on either.
- **Narrow histories of E1 and E2:** three seeds, F-SWSR4-01.
- **Repository modules, code unchanged:** `test_index_rebuild_db`, `test_increment11a_db` and the skipped-part classes of `test_search_waiting_db`: 138 tests, no failure.

### Mutants

Nineteen single edits of mine. The six in the index and purge code ran against the tests for losses in `test_index_rebuild_db` (16 tests). The 13 in the search code ran against the skipped-part classes and `test_increment11a_db` (96 tests). Five of the survivors (m09, m12, m13, m15, m16) also ran against `test_increment16c6a_db`, `test_increment11b_db` and `test_increment16c_db` (150 tests each) and survived there. Other modules may catch some.

- **Rejected, 6:** a lost part across the cut is ignored; the seek point moves past the first note; parts counted from the last row; spans summed instead of distinct; groups mix scopes; an unbuilt E2 is not named.
- **Survive and break a rule, 3 in the rewind:** see F-SWSR4-04.
- **Survives, harmless, 1:** the rewind moves all versions (more work only).
- **Survive in the counts and names, 9:**
  - m09 unavailable parts counted by rows;
  - m10 the part at a budget stop left out;
  - m11 a stopped scope without its number of parts;
  - m12 the later blocks not named after a stop inside a block;
  - m13 and m14 all spans of a partly read E1 or E2 part counted as missed;
  - m15 a scope that the budget never reached not named;
  - m16 the delta's spans not subtracted;
  - m18 the text without the number of spans.

## Not examined

- A real restore, the daemon's own worker loop, processes killed inside a transaction, and two workers at the same moment.
- The 120,000-span time, ranking quality, and paths that need a Unix socket.
- Real answers over more than two scopes. The sizes above come from simulated entries.
- The chunker, except where R4 touches it. The author's other modules and mutant entries rest on the author's logs.

## Disclosures

- **Material findings.** The five above. I launched no agents.
- **Realized results.** I produced and reviewed test, timing and random-history results on synthetic stores. No study data and no gate evidence. Null envelope: apart from the findings I found nothing material in what Tests lists. "Not examined" names the rest.
- **Variants.** Three code states: before R4, R4, and one trial repair of mine for F-SWSR4-01, the only one I tried. Nothing was selected among repairs. The second set of A histories was written and then made narrower after the first forms showed no fault on the code before; all sets are reported. The mutants are not variants for selection. The author reports six states, and I know no more about earlier ones.
- **Tensions with accepted D1/D2 authority.** The findings rest on D4. For the numbers I rely on D1 1.22 F-46 item 3 as read by D-209. I searched `history/SEMANTIC_EVOLUTION.md` by keyword and the file names in `workplans/active/`. I found no new tension. Known from the earlier rechecks: F-080-01 (asserted by Sol, AI, against the reading of F-46.3; settled by D-209). Not reached: Git history, records outside this tree, and a full reading of every record.
