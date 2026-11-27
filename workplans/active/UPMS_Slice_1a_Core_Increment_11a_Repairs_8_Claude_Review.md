# UPMS Slice 1a-core Increment 11a Repairs Review, Round Eight (Claude, not independent)

## 1. Reviewer, harness and date

- **Reviewer:** Claude (Anthropic), Opus 5.5 (`claude-opus-5-5`). Claude also wrote the repairs, so under AGENTS.md **this review is not independent**. It cannot replace the Codex (Astra) pass that must come before any PASS of record.
- **Harness:** a read-only Claude Code subagent. I used only `git log`, `git show`, `git diff`, `git status`, `git rev-parse`, `git merge-base`, `git grep`, `grep`, `sed -n`, `awk`, `tail`, `ls` and `sha256sum`. I launched no agents and ran no repository code, tests, mutants or databases. I wrote two scratch copies of committed blobs (`git show … > $TMPDIR/…`) so I could grep them. I created, changed or deleted no repository file.
- **Date:** 27 November 2026.
- **Subject:** `f12d96e..f8a0d96` (one commit) on `upms-increment-11a-r6`, worktree `.dev/wt11a6`. HEAD is `f8a0d961818fbf454767d9e7c6b1b20571d7e4ff`.
- **The worktree changed while I reviewed it.**
  - At the start, `git status --short` was empty.
  - Later it showed uncommitted changes to `src/upms/daemon.py`, `src/upms/mcp.py`, `tests/test_coordination.py`, `tests/test_increment11a_db.py`, `tests/test_index_e2.py` and `tests/test_lifecycle.py`.
  - I reviewed the committed tip only. Every search-path source file I read has the same hash in the worktree as in `f8a0d96` (§2). I read the tests from the committed blobs.
  - I did not review the uncommitted changes.
- **Anchoring:** I used the round-seven record only for the R7 and O-1 dispositions. I rebuilt the contract from the accepted text and traced the code against it. Every counterexample below is a static trace, not an observed run.

## 2. Files read and their SHA-256

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_8.md` | `9b16983173efb6f66fafa565e423db5ec594b4da879068aaeb36d54255795b1f` (matches the brief) |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md` (hash; scope as the request states it) | `b8259f7766fc30daa71461ea7fc442035fc7e94e4508d71c2eb90e850bd06c76` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_7_Claude_Review.md` | `8fd2d3d80817f2352a906c1da142c3f1eb5af2f34764a528d13c07362b9d403b` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_3_Claude_Review.md` (grep, `output_ineligible`) | `ce9bd37f67efe82339763c09cc1c70a358b96bcdf82aaf66ac86cb247d5bc5e3` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` (§9.4, §10.1–§10.10, §16, §19 tool bound) | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` (§6, §7) | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` (§9.5, §10.1, §7.4 restriction tags by grep) | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` (R5, R6, RT5, T148, T167) | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` (§16.2, F-46) | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `.dev/wip/oq16/draft.md` (§9) | `306ae408ed895b34e32681e857866e5db930078f06e2220a852596a663561eb1` |
| `src/upms/search.py` at `f8a0d96` (whole search path) | `08a6835b6bdd42627cbec37afa9c25959f90d35a561e1470544f677ef7c6822a` |
| `src/upms/index.py` (`Segment`, `published`, `Snapshot`, `_evaluate`, `term_statistics`, `_unavailable`) | `9973406c17c11575abcd1149fe93e0dffc4c18ff279f522e5e610795ab8f35dc` |
| `src/upms/e2.py` (`lookup`, `evaluate`) | `58428b18dd9d259b0e62f57b16fb1789a0ed86b39175b8a6494db067d94cd960` |
| `src/upms/similarity.py` (whole) | `a59ac5d2c8145ae57618c960f63399474c66b04cc12430f41098fe48eb1159e8` |
| `src/upms/authz.py` (`rights_on`, `tags_allow`, `TAG_SEMANTICS`, `_rendering_blocked`, `readable`) | `3e986dceadb64e116239b241e7cf0a9bcba87c5cf4dd7ab4a70c10d5230507bc` |
| `src/upms/rendering.py` (`inactive`) | `311370f89f3613bfe1014c67595c2ead299ca55958efec115c62defe4b747003` |
| `src/upms/index_jobs.py` (`evaluate`, `schedule`, `begin`, `_begin_a`, pruning incident) | `a4b8cae8a3558ab84cb7c883a83f94229682a2e4a50000e675c5778ce9b44c2f` |
| `src/upms/scope_controls.py` (`add_restriction_tag` write) | `ef23bb30da4a7ca39c211f0598b763ddb4b088ee43d2480f3b7cb0419633a4d0` |
| `src/upms/tokens.py` (opacity, by grep) | `e4b8454a7c182c5190e21affc3405827383c8351d5ac0c92e3580a9af3b08005` |
| `src/upms/coordination.py` (`load_key`) | `bf63c584e94ad291a8d666c8de91a3d716b3f99aa6fdb7b612e8deda8a701494` |
| `src/upms/lexical.py` (`SURVIVING`) | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` |
| `src/upms/README.md` (I-104, I-200 to I-209) | `f6704df8279ddf08eca32bece686370c5c447d5098e606d4a157919700819a61` |
| `tests/test_increment11a_db.py` at `f8a0d96` (range diff; helpers; `T14`) | `43011f2a631bd57f357cc759e6c59de3237677152ada90d57c47f51759c2d983` |
| `tests/review_mutants.py` at `f8a0d96` (range diff) | `27c79cef67e01d55e3dfaa2fcc49c0ed5da6ff75e75476717c2fdedfc2cd30b3` |
| `tests/README.md` at `f8a0d96` (round-eight table) | `cf23b7fadb0052db8343b2312904abf9bc64383394d9e6eb86f4ca9cab7f37d2` |
| `tests/test_index_e2.py`, `test_coordination.py`, `test_daemon.py`, `test_lifecycle.py` at `f8a0d96` (failure sites) | `1c3ebd7f…e8e`, `5aa634a2…070`, `ab98c830…1f1`, `23c5a765…4b5` |
| `.dev/logs/wt11a6_t3.log` | `cda7ce7db7626dd423933ff3d6f505d8bc8062ef798207a8465c9ec23c782e9b` |
| `.dev/logs/wt11a_unix5.log` (finished) | `dc0ae62d56e6220a76c59f9686cbdbab621cdce2db9004b617a5f76d67611911` |

**What the logs show:**
- `wt11a6_t3.log`: "Ran 58 tests … OK", exit 0. It names no commit, but its time (12:12) matches `f8a0d96`.
- **`wt11a_unix5.log` has finished, and it failed.** It ran the whole suite in `.dev/wt11a` at `3ef0bfc`: "Ran 937 tests … FAILED (failures=3, errors=11)". The request still describes this run as "running". See R8-4.
- No mutant log exists after `m11a6.only` (26 November).

## 3. SERIOUS CHALLENGES

**No new SERIOUS CHALLENGE.**
- R8-2 brings core §7.4 (a UPMS-derived representation carries the union of its inputs' tags, and every reader must satisfy them) into contact with F-46 item 2, D2 §7.2 item 3 and T148.
- The two texts can both be met: segments can be laid out so that no segment mixes tagged and untagged inputs, and R6 delegates the layout to D4. The defect lies in the implementation's layout and check, not in accepted text.
- If D3 reads §7.4 so that per-segment refusal is unavoidable, the finding becomes a SERIOUS CHALLENGE to D3.
- SC-I11A-01, -02 and -03 remain with their owners. I did not re-assess them.

## 4. Disposition of R7-1 to R7-4 and O-1

| Item | Disposition |
| --- | --- |
| **R7-1** a stopped coordination population showed hidden records by the part's presence, its scope and the status | **Repaired for confidentiality, but the repair has an unbounded cost (R8-1).**<br>• `stop()` now runs once before the rows (search.py:696) and then only at rows that passed `authz.readable` and `rendering.inactive` (701–703). The part carries `scope: None` and `records: None` (687–694).<br>• Round seven's (a) and (b) now give identical output: under a clock that has already passed, both worlds stop before the loop.<br>• A stop inside the loop happens at a readable row, so `found` and the status depend only on readable rows.<br>• I found no same-resource-outcome counterexample.<br>• **The cost:** consecutive hidden rows now run with no checkpoint. |
| **R7-2** an unordered trim under-counted | **Repaired.**<br>• `checked - len(ordered_keys)` (1029) is computed after the cut, both for a group cut and for an `inside` cut.<br>• The new test keys plain < (S…) < (S…), with the source and its rendering in one group. With `CANDIDATE_CAP` 2 the cut moves back to 1 and trims 2, so the test is deterministic whichever ID order S and R have.<br>• Mutant `c11a_r8_trim_count_before_cut` would report 1, so the test kills it. |
| **R7-3** texts | **Repaired.**<br>• I-207 now names the unordered exception, the one-member/one-scope case, the page re-run refused as `search_projection_changed`, and the block formula with its linear tail.<br>• The `_blocks` docstring is corrected.<br>• Draft §9 now lists R5-2, R5-3 and the page continuations.<br>• Exactly: 7 blocks cover 32,512 items, and the formula gives about 8 there ("about").<br>• **Residue:** the new I-207 sentences on R7-1 and O-1 are inaccurate in two places: R8-1, and "reads" in R8-3. The `execute` docstring still says the key is "(commit position, revision)" (pre-existing, Low). |
| **R7-4** tests | **Partly repaired.**<br>• The R7-1 test now compares two worlds, and the R7-2 test reaches the group back-off.<br>• Two gaps remain: the in-loop order is not pinned on its own, and O-1 is untested (R8-5).<br>• No mutant run exists at any commit after `m11a6`. |
| **O-1** A segments holding only hidden records named their problems | **Repaired for the per-segment case; two residues.**<br>• `covers` (1134–1146) skips segments whose position range holds no position of the reader's population. That test depends only on visible positions and segment ranges.<br>• **Cost (R8-3):** `similarity.published_vectors` still fetches each served-version body (`segment_body`, similarity.py:166) and queries the policy before `covers` runs. Skipped segments get no budget check.<br>• **Layout (O-2):** how many problem parts name the reader's population still follows segmentation, and segmentation counts hidden records. |

## 5. New findings

### R8-1 — Medium (cost against the hard cap; not a contradiction of the answer): the R7-1 repair lets hidden coordination rows run past the deadline with no checkpoint

**Location:** search.py:700–706, in the range. Hidden or inactive rows `continue` before `stop()` is reached.

**Counterexample:**
1. Reader C holds a session grant that limits it to its own session's records, or the scope's coordination records carry tags. Scope S then holds, for example, 5,000 coordination rows that C may not read.
2. The deadline passes after the check before the loop, in row 0.
3. Each hidden row costs `authz.readable`, which is `rights_on` (several queries: target, tenant, scope rights, grant, inactive, containment), plus a second `rendering.inactive`.
4. The loop runs all 5,000 rows with no check: seconds of work past a 0.2 s or 1 s cap.
5. At `f12d96e` the check ran at every row, so the overrun was at most one row.
6. This is against D2 §7.4 ("hard caps … on reaching either, it stops") and D4 §16 ("Execution stops"). The latency also grows with the hidden count. That is a larger timing channel than before, although timing is measured separately (core §10.1).

**Bounded repair:** check `stop()` at every 256th row counted over all rows, as `Snapshot` does for eligibility, and keep the scope-less part. The only remaining dependence is where a deadline that passes inside the loop falls. That is the same class as the eligibility checkpoint already accepted under T167's resource-outcome boundary. Otherwise, state the overrun as a limit in I-207.

### R8-2 — High, blocking (outside the range: E2 `lookup` since 10a, exposed by 11a's search coverage): a tagged record that no reader may read makes its E2 segment report `output_ineligible` in every reader's coverage

**Location:**
- `e2.lookup`, e2.py:182–183. The check `not authz.tags_allow(snapshot.caller, tags)` reads the tags of the E2 segment's processing record. Those tags are the union of all its inputs' tags (index_jobs.py:453, generic `begin`, with no tag filter in `lexical.SURVIVING`).
- `authz.TAG_SEMANTICS` is empty in production, so any tag fails `tags_allow` for every caller.
- Search surfaces the result through `_skipped` (search.py:522), `out.complete = False`, `_total` → `unknown` (1667), absence withheld (1689), `_unknown_so_far` → `u` on continuations, and the text "skipped: structural:N E2 segment in S: output_ineligible".
- I-104 states the availability loss, and Astra supported it in 10a. I-200 to I-209 do not state the disclosure, and 11a's search is the first reader-facing path to report it.

**Accepted text contradicted:**
- F-46 item 2 ("Coverage speaks only of records the reader may know exist");
- D2 §7.2 item 3 ("no displayed number, explanation or continuation is computed from hidden content");
- D4 §10.5 (RT5);
- T148: same resource outcome, "a reader without `read` on a tagged record … gets the same coverage text and counts as a reader for whom no hidden match exists".

**Counterexample:**
1. Reader C reads scope S. Y is readable and holds the text "deployment notes for #42".
2. World B also holds X in S, with tag `embargo` added before the E2 build. That build produces one E2 segment G covering both Y and X.
3. Query: `query_text: "deployment #42"`. `compile_request` adds a structural member for `issue:#42`.
4. **World A:** G is evaluated; the total is `exact`; skipped holds no E2 part.
5. **World B:** `lookup` raises `output_ineligible` for G and produces `Part("unevaluated", 1, "output_ineligible")`. The result:
   - the skipped part `{route: "structural:2", scope: "S", part: "E2 segment", spans: 1, reason: "output_ineligible"}`;
   - `evaluated` is 1 lower;
   - the total is `unknown`;
   - continuations carry `u: true`.
6. With a query whose only match would be the structural one, world A states absence and world B does not.
7. If the window was capped, `_exact_elsewhere` also withholds proposals as `exact_status_unknown`.
8. No budget or cap is involved. Both worlds are complete in the resource sense, so this is T148's same-resource-outcome case.
9. Y's structural match is also lost for every reader in any segment that holds a tagged record.

**Bounded repair (D4 owns the layout, R6; D3 should confirm the reading of §7.4):**
- **Preferred for this slice:** leave records whose tags no reader can satisfy (with the empty registry, every tagged record) out of E2 inputs, and E1 inputs for consistency, as `_begin_a` already does with `excluded` (index_jobs.py:509). Record them in the manifest. The segment's union of tags is then empty, and I-104's rule stays true. No reader's population ever holds such a record in this slice, so nothing is lost.
- **Alternative:** read §7.4 per entry rather than per segment. Postings are already filtered by `ref not in eligible`, and E1 has no segment check. This needs D3's agreement.
- **Test:** two worlds with a structural query over Y, with and without an embargoed X in the same E2 segment. Assert that skipped parts, totals, absence and the text are equal.
- **Not assessed:** a tag added after a build updates no segment record (no handler for the `restriction_tag_added` outbox). That is a core §7.4 enforcement question for D4, outside search.

### R8-3 — Low (cost and text): O-1 skips non-covering A segments after fetching their bodies, and without a budget check

**Location:**
- `similarity.published_vectors`: similarity.py:166 fetches the body (up to `MAX_BODY_BYTES`, 128 MiB) and line 170 queries the policy for every served-version segment.
- search.py:1146 applies `covers` only afterwards and `continue`s before the budget check.
- I-207 says the route "reads … only A segments that hold some span of the reader's population".

**Counterexample:** a scope whose A tier has many segments built over records hidden from C. Every such body is fetched and discarded, with no checkpoint between them. Before O-1, the check after each segment bounded the overrun to one fetch.

**Repair:**
- Pass `covers` into `published_vectors` and test it before the version check and before `segment_body`. Skipped segments then cost only an in-memory comparison.
- Correct I-207's "reads".

### R8-4 — Medium (evidence and regressions on other paths; blocks a PASS on evidence, not by itself a contradiction of the answer): the whole suite fails at the committed tip

**Evidence:**
- `wt11a_unix5.log` at `3ef0bfc` shows 3 failures and 11 errors.
- None of the implicated files changed between `3ef0bfc` and `f8a0d96`: `tests/test_index_e2.py`, `test_coordination.py`, `test_daemon.py` and `test_lifecycle.py`, and `src/upms/mcp.py` and `daemon.py`. For `test_coordination.py`, `mcp.py` and `daemon.py` I compared hashes; for the rest, the diff stat. So the failures stand at the tip (inferred, not run).

**The failures:**
1. **Eleven errors in `test_index_e2.Offline.test_T142_offline_segment_and_reference_agree`.** Its local `Jobs.evaluate(self, snapshot, plan)` takes no `stop`, while 11a's `e2.evaluate` passes `stop=`. 10a's T142 agreement evidence no longer runs.
2. **Two failures (`test_coordination`, `test_lifecycle`).** The tool definitions measure 2,113 stand-in tokens against a test bound of 2,000. D4 §19 says "All UPMS tool definitions together stay within 2,000 reference tokens". The tip does not show that bound in the pinned tokenizer.
3. **One failure (`test_daemon.test_no_receipt_carries_a_commit_position`).** The `session_open` receipt now carries `retrieval_configuration` and `retrieval_ordering`, which I-209 announces. The test pins the exact key set.

**Note:** the uncommitted worktree edits, which I did not review, appear to address these, including a proxy bound of 2,400 justified by "the stand-in overcounts by about a fifth".

**Repair:**
- Commit the fixes.
- Measure the tool definitions with the pinned tokenizer against D4 §19's 2,000. Do not relax only the proxy.
- Update the T142 stub to accept `stop`.
- Rerun the whole suite and the 57 mutants at the final tip.

### R8-5 — Low (tests)

1. **R7-1's in-loop order is not pinned on its own.**
   - The test's clock passes before the population, so only the check before the loop is exercised.
   - A mutant that keeps that check but moves the in-loop `stop()` above `authz.readable` would survive.
   - Pinning it needs a deadline that passes inside the loop, for example while a readable row's key loads, followed by a trailing embargoed row. Then compare the two worlds.
2. **O-1 is untested**, as the README states.
3. **No mutant outcome exists at `f8a0d96`, `f12d96e`, `789d083` or `3ef0bfc`.**

### Observation O-2 (outside the range; Low; for Astra and D4 R6)

**The issue:** the number of per-segment parts naming the reader's population follows the index layout. This covers E1 segment parts (for example `index_key` and `segment_key_or_integrity` for old-key segments), E2 segment parts, A `version` and `missing` parts, and the E1 delta boundary `lowest`. The layout counts hidden records: `schedule` starts a MERGE at ≥ 8,000 spans counted over all records (index_jobs.py `schedule`).

**Example:** in world B, 8,000 hidden spans trigger a MERGE at once. In world A the merge waits for the 45 s age trigger. During that interval the reader sees fewer old-key segment parts in B than in A.

**Size:** the channel is transient and low-bandwidth. It still sits against D2 §7.2 item 3 and R5's shared-structure clause. One remedy is to aggregate parts per scope and reason, summing their eligible span counts, rather than naming each segment.

### Other checks (no defect found)

**Population and eligibility:**
- `Snapshot` checks `authz.readable` per span.
- Renderings are readable only with a readable source and readable or deleted links (`_rendering_blocked`).
- Filters and `bound` apply.
- The eligibility checkpoint counts over all spans, which is T167's resource outcome.

**Identifiers:** they reach only targets in the population or in the readable coordination set. A hidden key gives the same path as a nonexistent one.

**Counts:**
- Population blocks, spans, records and candidates count eligible items only.
- The in-block coordination checkpoint counts readable records.
- `unprocessed`, `degraded` and `rendering_only` count eligible spans only.

**BM25:**
- `term_statistics` counts documents and df over the population only.
- Its pruning decisions read the whole segment dictionary but change only cost and the internal `pruned` status, never a named part.

**Similarity:**
- Vectors pass `eligible_spans` (tags ⊆ `SATISFIED_TAGS`) and `eligible`.
- `seen % 256` counts only eligible rows.
- `withheld_as_exact_elsewhere` and `proposals` are computed over eligible subsets. The exception is R8-2's effect on `_exact_elsewhere`.

**Continuations:**
- `next_cursor` and `n` come from eligible keys.
- Tokens are AES-GCM.
- The fingerprint covers only eligible items and events.
- `token.scopes` is revalidated.

**Text rendering:** it cites only page items.

**`covers`:** the bisect is correct, the closure is bound correctly, and an empty population skips every segment.

**R7-2 and R7-3 paths:** no regression found.

**Test change:** the F03 test change is sound.

## Recommendation

**NO-PASS for increment 11a within its stated scope.** This is not a PASS of record.

**What it rests on:** R8-2, a concrete static trace.
- Two worlds differ only by a tagged record that no reader may read, in the same E2 segment as a readable record. Neither world hits a budget or a cap.
- Their `search` answers differ in skipped parts, the `evaluated` count, the total status (`exact` against `unknown`), absence, continuation `u` and the text.
- That contradicts F-46 item 2, D2 §7.2 item 3, D4 §10.5 (RT5) and T148.
- The finding lies outside the range, in 10a's E2 code, but it is reached through 11a's search coverage. The repair is bounded (leave tagged inputs out of E1 and E2 as A already does) and needs D4 and D3 only to confirm the reading.

**Also needed before a PASS:**
- R8-4: a green whole suite and the mutants at the final tip, with D4 §19's tool bound measured in the pinned tokenizer.
- R8-1: repaired, or stated as a limit.

**Non-blocking:** R8-3, R8-5 and O-2.

**What looks sound:** R7-1's confidentiality (with its cost noted), R7-2, R7-3 and O-1's per-segment case.

**What I checked:** every field of the `search` answer against hidden-record dependence:
- population, eligibility and filters;
- the coordination population and its stop;
- identifiers;
- E1 parts, delta, gaps and pruning;
- E2 parts and their tag check;
- BM25 statistics;
- the similarity route (scope parts, segment problems, the per-row checkpoint, proposals, `_exact_elsewhere`, `withheld_as_exact_elsewhere`);
- `unprocessed`, watermarks and token opacity;
- totals, `_unknown_so_far` and absence;
- `next_cursor`, the fingerprint and continuation issuance;
- the `_memory_result` coverage fields and the text rendering;
- renderings and their source and link readability.

I also checked every changed line, test and mutant in the range, and the two logs.

## Disclosures

- **Material findings:**
  - R8-2: High, blocking (outside the range).
  - R8-1 and R8-4: Medium.
  - R8-3 and R8-5: Low.
  - O-2: an observation, Low.
  - I launched no agents. I used no tools beyond the read-only commands in §1.
- **Realized results and null envelope:**
  - I produced only hashes, Git observations and static traces.
  - I reviewed two realized results: `wt11a6_t3.log` (58 tests OK; the commit is inferred from its time) and `wt11a_unix5.log` (whole suite at `3ef0bfc`, FAILED with 3 failures and 11 errors). I found no mutant logs after `m11a6`.
  - I ran nothing and prepared no gate evidence.
  - I establish nothing about:
    - suite or mutant outcomes at `f8a0d96`; R8-4's persistence is inferred from unchanged files;
    - latency or the real per-row and per-segment costs in R8-1 and R8-3, which are derived from the code path, not measured;
    - the pinned-tokenizer size of the tool definitions;
    - how often merges and appends happen (O-2);
    - retrieval quality;
    - concurrency.
  - I did not examine:
    - the uncommitted worktree changes;
    - `analyzer.py`, `lexical.py` beyond `SURVIVING`;
    - `eq.py`, `chunks.py`, `embedding.py` beyond constants;
    - `delivery` and the release gate;
    - `lifecycle.suppressed`;
    - `_page_texts`' payload reads in depth;
    - the worker's E2 build path;
    - the daemon and MCP wiring;
    - tests outside the range other than the failure sites.
- **Variants:**
  - I evaluated none by execution.
  - By reasoning only, I traced:
    - worlds with and without hidden records, for coordination rows (before the loop, inside it, trailing, two scopes), A segments (covering and not covering), E2 segments (mixed tags) and merges driven by layout;
    - `CANDIDATE_CAP` 2 and 200;
    - ordered and unordered windows, with a group cut and an `inside` cut;
    - rendering ID order R < S and R > S;
    - each new or changed mutant against its test.
  - Nothing was selected on results.
- **Recorded tensions against D1 and D2:**
  - I read D1 1.22 F-46 and §16.2, D2 1.11 §6 and §7, annex R5, R6, RT5, T148 and T167, D4 §9.4, §10, §16 and §19, and core §9.5, §10.1 and §7.4 (tags).
  - I grepped `workplans/active/` for SERIOUS CHALLENGE lines naming F-46, T148, T167, restriction tags or D2 §7.2. The hits concern earlier core revisions.
  - I grepped the 10a reviews for the segment-wide tag rule. Astra supported I-104's "stated segment-tag limitation" as an availability limit, before any reader-facing search reported it.
  - I did not read the D1 tension maps, the full owner-decision records or every standing SERIOUS CHALLENGE record, so I cannot exclude a tension recorded there.
  - I found no recorded tension against F-46 item 2, D2 §7.2 item 3, T148, T167 or D2 §7.4.
  - **What each finding relies on:**
    - R8-2: F-46 item 2, D2 §7.2 item 3, D4 §10.5, T148, and core §7.4 as context;
    - R8-1 and R8-3: D2 §7.4 and D4 §16;
    - R8-4: D4 §19;
    - O-2: D2 §7.2 item 3 and annex R5.
