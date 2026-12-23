# Review of the Slice 1a-core chunker follow-up · 23 December 2026

## Verdict: PASS for `d52ce22` against `e2b8fdb`, with three low findings that do not block

F-CHR2-01, -02 and -03 are closed. In 5,304 comparisons with a full scan of the published vectors, a search never stated a wrong number of waiting spans; in 122 of them, with very short deadlines, it said `unknown`. No path that I found opens, merges or carries a vector of an identity that its plan does not bind. Version 1 is unchanged.

**SERIOUS CHALLENGE:** none.

**Who reviewed.** Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code, I wrote none of it. Claude also wrote the earlier review, its disposition and the amendment, so this is outside review of the code only. SSDP 7.2.1. It accepts nothing.

## Subject

An export of `d52ce22`. I changed no subject file. All seven hashes match the author's report, and undoing the diff gives the four source hashes that the report names for the export.

| File | SHA-256 |
| --- | --- |
| `src/upms/index_jobs.py` | `1f4fcb2225f13c631ff5c3aabb234d787a44b1f8b4e617590d7060a2cd3e59e1` |
| `src/upms/search.py` | `d5ee31da8b53200901044ee350496fdd18b6af5f6b018c1755ee598241ca5795` |
| `src/upms/similarity.py` | `50448547f9f48dddc07cf5e8608b3dd031b1e09bec09aef65a8cc370ea3a142a` |
| `src/upms/worker.py` | `5af5f7ddf406267f8268ceaea7a4ea41f4ddc193371e5160bb371b2e1116a2e6` |
| `tests/review_mutants.py` | `b9b576a9537aae5ea100fdbc354da71189158f14bf7fd6b5746f462231c54fde` |
| `tests/test_chunk_structure.py` | `add5c1afcbeffd7589f2233c8aafd2a91e867ab754a450a456f1036b519500f3` |
| `tests/test_increment10b_db.py` | `cd67f70cc7afc6fc6a161d6af16953bf73f7a423183b7c384140f1d52f1d4dc5` |

## State of the old findings

| Finding | State | What I ran |
| --- | --- | --- |
| F-CHR2-01, deletion never finishes | Closed | The earlier review's cases now reach `complete`; the old segment, body and key are gone. My further cases are under question 2 |
| F-CHR2-02, wrong count of skipped passages | Closed for `search` | The four earlier cases give 1 span each. Random walks under question 3. Two summaries still count whole records: F-CHF1-01 |
| F-CHR2-03, rules without a test | Closed | All nine edits of the earlier review and the three stale mutant entries: each is caught by the test named for it |

## New findings

### F-CHF1-01 · low · does not block · status and discovery count every span of a record that has one skipped passage

- **Case, run.** A record of three spans, the middle one skipped. `search` says 1. The count of unembedded spans in status and `unknown_structure` in `discover` say 3, and `discover` calls it `exact`. It is the same after one batch, after a merge and after a rebuild. No work is left to do, so the number stays.
- **Rule.** D4 §10.7: `discover` gives "the count of spans whose structure is unknown (unprocessed, …)". §10.5 fixes the exact rule for `search`. I found no clause that fixes the number in status.
- **Is it new?** Partly. In one batch both already said 3. After a merge or a rebuild they said 0, because the row was lost, and now they say 3. The error is now always too high, never too low.
- **How likely.** Not at the real limits: a passage has about 310 positions at most, against 512. It needs a later version with larger limits.
- **Does it matter?** Little today. An older test (F-I11B-02) even expects `discover` to count all spans of such a record. Nothing is scheduled, served or refused because of it.
- **Smallest repair.** State in README readings I-193 and I-211 that these two count whole records in this case, and change it before a version with larger limits. Sharing the count of `search` would cost them decryption.

### F-CHF1-02 · low · does not block · two needed guards have no test

Both guards are right in the code. Removing either gives a serious result, and the tests I ran do not see it.

| Edit in `search.py` | What happens | Input that shows it |
| --- | --- | --- |
| `if catalog:` removed in `_waiting_scope` | The whole search fails with an `IndexError` | A rendering whose passage is skipped, while its batch is staged and nothing is published |
| `_missing_chunks` compares only the number of the version, not the full identity | The skipped passage counts as present, because the old part has it: 0 instead of 1 | A record in a published part of the earlier version 2, then rebuilt with one passage skipped |

- **Why the second one matters more now.** Before this change the reader refused such a part, so a slip there gave `unknown`. Now the reader opens it, and this line is the only guard.
- **Tests run on the edits.** First edit: the three new classes on skipped passages and `ChunkCoverage`. Second edit: these, `EarlierIdentityPurge` and the other two identity classes, and `WaitingPublication`. I did not run the whole suite on them.
- **Rule.** D4 §10.5 and §9.3 ("a plan uses only segments of its own … version").
- **How likely.** Only after a later edit. No new test skips a rendering at all.
- **Smallest repair.** Add the two inputs as tests. Mine are in `scratch/mine/ren.py` and `scratch/mine/old.py`, and both pass on the code as it is.

### F-CHF1-03 · low · does not block · the change breaks the anchor of one registered mutant

- **Case, run.** `review_mutants.py --check-anchors`: `sws_r2_n14_exclusions_any_version` matched before and no longer matches, because the statement it edits was rewritten. The author repaired three anchors and does not mention this one. In total 38 of 1,792 anchors are invalid now, 40 before.
- **Rule.** `tests/README.md`: the check covers every definition, and the full runner does the same check first.
- **Effect.** Evidence only. I made the same edit by hand, and its named test still fails on it.
- **How likely.** Certain.
- **Smallest repair.** Give the entry a new anchor when this change is merged with search round R4, which works on the same file.

## Answers

**1. Old findings.** All closed, see the table.

**2. Identities and purge.**
- *Opening and serving.* Search, the refresh of cached copies and the waiting count compare the full identity before they open a body. A merge selects its parts by the full identity. I built two old parts and two new ones and merged: only bodies of the new identity were opened. Weakening the comparison in search or in the selection of parts makes the author's tests fail.
- *The new check itself.* Removing it changes nothing I could see, because the seal of each vector already binds the segment's full identity. It is a harmless second check.
- *Purge.* I looked for the deleted record in every published and staged part of every identity afterwards, and for bodies without a segment. Nothing was left in these cases: an earlier version 1; a version number that the code no longer knows; a rendering, and then its source, in an old part; a correction with two old published parts and one old staged part. The surviving records kept their vectors.
- *Remaining, and known.* Old parts are never retired. Each purge that touches one rewrites it under its old identity.

**3. Skipped passages.**
- *Method.* Random walks over two scopes: capture of 1 to 5 spans, append, merge, rebuild, small batches and small parts, loss of a body, deletion, correction, redaction, renderings, and passages that fail for a while. After each step I compared the stated number, with and without a language filter, with my own full scan. Up to 10 names were compared too.

| Walks | Comparisons | Wrong | Unknown |
| --- | ---: | ---: | ---: |
| Configuration 2 (17) | 3,840 | 0 | 0 |
| Configuration 1 (4) | 800 | 0 | 0 |
| Configuration 2 with random deadlines of 0 to 40 ms (3) | 664 | 0 | 122 |
| The code before the change, one of the same walks | 280 | 76 | 0 |

  The 17 walks hold 73 merges, 92 appends, 143 rebuild batches, 48 lost bodies, 21 deletions, 22 corrections and 12 redactions. When the budget stops, the number is `unknown`, never wrong.
- *Can a row stay too long?* Text and identity of a revision never change, so the skip stays true. Deletion and redaction remove the row. A correction leaves the row of the replaced revision. It does no harm in the count, since that revision is no longer in the population; a read of the old revision can still name the reason.
- *Can a row be lost while true?* I found no way. A record that gets a restriction tag later has its reason replaced by `processor_ineligible` at the next build. Then all its spans count, which is right, and the code never removes a tag. This I only read.
- *Other readers.* The scheduler and readiness do not use the reason: no work was left and the scope was ready. Status and `discover`: F-CHF1-01. A read of the record names the reason for the whole record, which is true as far as it goes.
- *Cost, no finding.* A record with a row makes each search open its part and cut its text again: 15 ms for a record of 250 chunks, against 0.5 ms. At orientation's limit of 0.2 s, in a scope of 3,000 chunks, the number was then `unknown`. §10.5 allows that.

**4. Version 1 and the work offered.** No change. Version 1 never has such a row. Its windows, inputs and heading paths are equal in 300 hostile texts and 120 project files, and 11 vectors are equal byte for byte. The selection of waiting spans for indexing does not read the rows. `test_search_waiting_db` and `test_index_rebuild_db` pass.

**5. Can the new tests fail?** Yes. Of 13 edits of my own, project tests catch eight: rows deleted again, skipped records counted whole, the recheck dropped, the recheck after a loss dropped, skips of unfinished spans dropped, the identity compared by number only in search and in the selection of parts, and rows of any version read. Five survive:
- two are F-CHF1-02;
- two concern the new prefix check (without the last dash, and removed), with no visible effect;
- one never deletes a row. That rule is older than this change and matters only if an excluded record becomes eligible again, which I believe cannot happen.

**6. Anything else.** Nothing else wrong or needless. The author's statements that I checked hold.

## What was run

At most four test processes at once, `nice -n 19`, over TCP.

- **Whole modules, all pass:** `test_increment10b_db` 51, `test_search_waiting_db` 53 (one skip), `test_index_rebuild_db` 42, `test_deletion` 38, `test_increment16c8d_db` 10, `test_chunk_structure` 51, `test_increment10b` 20, `test_outbox` 3.
- **Own cases:** 24 walks and one on the old code, five on identities and purge, one each on renderings, an old part, correction and redaction, the summaries, and cost; the seven database cases of the earlier review.
- **Edits:** 13 of my own, 12 repeated.
- **Failures of my own programs, repaired:** a setup that forgot that test classes share a database; a check of names that ignored unknown scopes, after which I ran those three walks again; a missing folder in the copy of the old code. Three module runs were cut off by my own time limit and run again in full.

## Not examined

- Modules not named above. For these there are only the author's logs. I did not recount the author's 1,412 passes.
- The failure of `test_X21_…` and F-SWSR4-01 to -04, as instructed.
- The merge with search round R4, which changes the same files.
- Unix sockets, restore from a backup with such rows, several daemons at once, an upgrade of a real instance.
- Parts near the limit of 128 MiB. The largest record had 250 chunks.

## Required answers

- **Material findings:** the three above. I launched no agents.
- **Realized results and null envelope:** yes, development evidence only. I examined waiting counts and names, vectors and their identities, deletion, key and body states, rows, model inputs, timings and results of edits. Materially not examined: the list above.
- **Variants:** two product states, before and after; two retrieval configurations; 25 single edits; one deadline variant. I tried no repair. Cases were chosen from the diff and from D4 §§9.3, 10.5, 10.7 and 12.7, walks by fixed seeds. No walk was left out. There is no held-out set; the earlier review's cases and the project files were used before. The author reports three product states, and I know no more about earlier ones.
- **Accepted D1/D2 authority:** no judgment here rests on it; the governing text is D4. I did not search the project's records for tensions against D1 or D2.
